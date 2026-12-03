# -*- coding: utf-8 -*-
"""Destination environments: solar flux, dark period, gravity, light time.

NEW IN v1.15.0, and the first table not inherited from economicspace Module 3.

WHY IT EXISTS.  The other five tables price a kilogram; none of them knows
WHERE.  Three first-order cost drivers in this dataset are functions of
heliocentric distance alone, and until this table there was nowhere to read the
distance from:

  * `operational_costs` carries "Power system specific mass", 60 W/kg, and
    its unit string is careful to say AT 1 AU.  What it cannot say is what to
    do about it: flux falls as 1/r², so the same array is worth a seventh as
    much at the main belt.  `solar_array_mass_factor` is the multiplier that
    row has always needed and never had.
  * `storage_systems` carries "Eclipse / night-side power fraction" and
    `operational_costs` carries an energy-storage specific energy.  What sizes
    a battery is not the fraction, it is the DARK PERIOD in hours, and the two
    barely move together: 38% of a 93-minute LEO orbit is a 35-minute battery,
    50% of a lunar synodic day is a 354-hour one.  A third more of the cycle,
    604 times the stored energy, and not the same spacecraft.
    `dark_period_hr` is the number you multiply by watts, where the dark is
    regular.  GEO's is a seasonal average, and its row gives the 72-minute
    design eclipse to size on instead (General_Research rc-876).
  * `operational_costs` carries "Autonomous mining control & AI (NRE)", which
    is a line item that exists because delay degrades teleoperation as range
    grows, by how much depending on the task and the control design.
    `one_way_light_time_min` is the delay: 1.3 s at the Moon, 22 minutes at
    Mars, 35 at the main belt.

WHAT IS DERIVED AND WHAT IS ASSERTED.  A row asserts the things a mission
measures — a distance, a mass, a radius, a rotation period, an illumination
fraction — and every column that follows from them is computed here rather than
typed in.  So a row cannot disagree with itself, which is the failure mode of
every hand-maintained table of derived quantities.

⚠️  EVERY DERIVATION USES ONLY IEEE-754 EXACT OPERATIONS: multiplication,
division and `sqrt`, all of which the standard requires to be correctly
rounded.  No `exp`, no `pow`, no `**0.25`.  That is deliberate and it is a
CONTRACT, not a style: it is what lets `environments.csv` join the other five
reference tables in the byte-identical-on-every-platform promise instead of
joining the summary in the few-ULP one.  `tests/test_parity.py` checks the
bytes on every CI platform.  If you add a column, add it in those operations or
state it as a literal; do not introduce a transcendental here.

⚠️  THE TABLE DOES NOT FLY A TRAJECTORY, and `au_mean` is a semi-major axis,
not where a body is on the day you ask.  `au_min` and `au_max` are the
perihelion and aphelion, so the flux at a real arrival date sits somewhere in
a band this table gives you the ends of.  For Didymos that band is a factor of
5 in available power.  Size for `au_max`.
"""

import math
from typing import List

from ._log import say
from .units import (AU_LIGHT_TIME_S, BLACKBODY_TEMP_1AU_K,
                    NEWTON_G_M3_PER_KG_S2, SOLAR_CONSTANT_W_PER_M2)

_REF_YEAR_ENV = 2026

# Earth's aphelion, in AU.  `max_earth_range_au` on a heliocentric row is the
# body's aphelion plus this: the two on opposite sides of the Sun, which is the
# conjunction geometry that sets the worst-case link budget and the longest
# command round trip.  Earth-bound rows state the orbital radius instead.
_EARTH_APHELION_AU = 1.0167


# ─────────────────────────────────────────────────────────────────────────────
# DERIVATIONS
# ─────────────────────────────────────────────────────────────────────────────
def solar_flux_w_per_m2(au: float) -> float:
    """Solar irradiance at `au`, W/m2.  `SOLAR_CONSTANT_W_PER_M2` / r²."""
    return SOLAR_CONSTANT_W_PER_M2 / (float(au) * float(au))


def solar_array_mass_factor(au: float) -> float:
    """Array area, and so array mass, per watt at `au`, relative to 1 AU.

    Exactly r², because flux is 1/r² and a panel's output is proportional to
    the flux on it.

    ⚠️  The GEOMETRIC factor only.  Far from the Sun cells also see low-
    intensity, low-temperature, radiation and operating-point effects that
    depend on the cell and the array, partly offset by higher voltage when cold
    (JPL D-101316, sec. 4.2.2); this does not model them.  Juno's design gives
    486 W at Jupiter orbit insertion against 15 kW theoretical at 1 AU (Bolton
    & Jun, slide 6), and its 2016 press kit more than 60 m2, about 14 kW at 1 AU
    and 500 W at Jupiter (p. 11); r² alone takes those 1 AU figures to 554 and
    517 W at 5.2044 AU, the Trojan row's distance (General_Research rc-943).
    Inside 1 AU the factor is below 1 and the neglected term is thermal
    derating, which pushes the other way.
    """
    return float(au) * float(au)


def blackbody_temp_k(au: float) -> float:
    """Equilibrium temperature of a rapidly rotating black sphere at `au`, K.

    The spacecraft-thermal number, not a surface temperature: no albedo, no
    internal dissipation, no body underneath radiating at you.  A real surface
    runs hotter on the day side and colder at night than this.
    """
    return BLACKBODY_TEMP_1AU_K / math.sqrt(float(au))


def one_way_light_time_min(range_au: float) -> float:
    """One-way light time over `range_au`, in minutes.

    Double it for a command round trip.  Delay degrades teleoperation by task,
    update rate and control design rather than at one threshold: in a NASA
    simulated lunar traverse, 4 s of added communication latency cut drivers'
    average speed including stops from 3.24 to 2.56 km/h (NASA/TM-20240001217,
    pp. 29-30).  The autonomy line in `operational_costs` is a scenario argued
    on its own, not from a light-second limit (General_Research rc-899).
    """
    return float(range_au) * (AU_LIGHT_TIME_S / 60.0)


def _surface_gravity(mass_kg, radius_m):
    """GM/r², m/s2.  None for a row that is an orbit rather than a body."""
    if mass_kg is None or radius_m is None:
        return None
    return NEWTON_G_M3_PER_KG_S2 * float(mass_kg) / (float(radius_m) * float(radius_m))


def _escape_velocity(mass_kg, radius_m):
    """sqrt(2GM/r), m/s.  Ignores rotation, which on a fast spinner is not a
    small correction: Didymos turns in 2.26 h and its equator sits within a few
    percent of the spin barrier, so the figure there is an upper bound on what
    leaving actually costs."""
    if mass_kg is None or radius_m is None:
        return None
    return math.sqrt(2.0 * NEWTON_G_M3_PER_KG_S2 * float(mass_kg) / float(radius_m))


def _env(name, kind, au_min, au_mean, au_max, cycle_period_hr, eclipse_fraction,
         max_earth_range_au, notes, mass_kg=None, mean_radius_m=None):
    """One environment row, with every derived column filled from the rest."""
    return {
        "name":                     name,
        "kind":                     kind,
        "au_min":                   au_min,
        "au_mean":                  au_mean,
        "au_max":                   au_max,
        "solar_flux_w_per_m2":      solar_flux_w_per_m2(au_mean),
        "solar_array_mass_factor":  solar_array_mass_factor(au_mean),
        "blackbody_temp_k":         blackbody_temp_k(au_mean),
        "cycle_period_hr":          cycle_period_hr,
        "eclipse_fraction":         eclipse_fraction,
        "dark_period_hr":           (None if cycle_period_hr is None
                                     else cycle_period_hr * eclipse_fraction),
        "mass_kg":                  mass_kg,
        "mean_radius_m":            mean_radius_m,
        "surface_gravity_m_per_s2": _surface_gravity(mass_kg, mean_radius_m),
        "escape_velocity_m_per_s":  _escape_velocity(mass_kg, mean_radius_m),
        "max_earth_range_au":       max_earth_range_au,
        "one_way_light_time_min":   one_way_light_time_min(max_earth_range_au),
        "reference_year":           _REF_YEAR_ENV,
        "notes":                    notes,
    }


# ─────────────────────────────────────────────────────────────────────────────
# ENVIRONMENT REFERENCE TABLE
# ─────────────────────────────────────────────────────────────────────────────
# `kind` is a closed vocabulary, the same discipline `status` gets on the launch
# and propellant tables, because a typo in a filter column removes a row from
# every filtered search silently:
#
#   earth_orbit      LEO, GEO.  Cycle period is the ORBIT period.
#   libration_point  Sun-Earth L1/L2.  No cycle; permanently lit.
#   cislunar         Lunar orbits and NRHO.
#   moon_surface     On a moon.  Cycle period is the rotation period.
#   planet_orbit     Around a planet.
#   planet_surface   On a planet.
#   neo              Near-Earth object, a < 1.3 AU-ish.
#   main_belt        2.0-3.5 AU.
#   trojan           Jupiter's L4/L5 swarms.
#
# ⚠️  `eclipse_fraction` is the fraction of the local cycle an asset spends in
# darkness, and on a BODY row that asset is on the surface.  A spacecraft
# station-keeping a few kilometres off Bennu is in sunlight continuously; a
# lander on it sees a 4.3-hour day and half of it dark.  The two size very
# different power systems and this column describes the second one.
#
# ⚠️  Rotation periods for the three generic rows (typical NEA, main belt
# inner/mean/outer, Trojans) are the ~6-10 h that the main-belt rotation
# distribution peaks at (Warner, Harris & Pravec, Asteroid Lightcurve Database).
# They are a population median, not a measurement, and an individual body can be
# anywhere from minutes to weeks.  Where the body is NAMED, the period is that
# body's measured one.

ENVIRONMENTS_REFERENCE: List[dict] = [
    # ═════════════════════════════════════════════════════════════════════════
    # Earth orbit and cislunar space
    # ═════════════════════════════════════════════════════════════════════════
    _env("Low Earth orbit (400 km)", "earth_orbit",
         0.9833, 1.0000, 1.0167, 1.545, 0.38, 0.000_002_674,
         "ISS-class orbit: 92.7-min period, up to ~36 min of it in Earth's "
         "shadow, both from orbital mechanics for a 400-km circular orbit "
         "(NASA's ISS Facts and Figures gives ~90 min and 16 sunrises and "
         "sunsets a day).  The most demanding eclipse "
         "DUTY CYCLE anywhere in this table - 16 charge/discharge cycles a day, "
         "5,800 a year - and the least demanding dark PERIOD.  Battery sizing "
         "reads the second, battery LIFE reads the first."),
    _env("Geostationary orbit", "earth_orbit",
         0.9833, 1.0000, 1.0167, 23.934, 0.012, 0.000_239_2,
         "Eclipses only near the equinoxes: two ~45-day seasons (GEO "
         "geometry), up to 72 min a day (ECSS-E-HB-31-01 Part 15A, "
         "'Maximum eclipse of 72 minutes'), so ~1.2% of the year averaged "
         "over it.  Full sun the rest of the time, which is why "
         "GEO arrays are sized on end-of-life radiation damage rather than on "
         "eclipse.  dark_period_hr here, 0.29 h, is that annual-average "
         "fraction times the 23.93 h day, a cycle-equivalent and not an "
         "eclipse: a battery is sized on the longest one, the 72-minute "
         "maximum, which NOAA's GOES-R design data book applies to its battery "
         "energy balance.  At 100 W that is 120 Wh against the 28.7 Wh the "
         "column gives (General_Research rc-876)."),
    _env("Sun-Earth L2", "libration_point",
         0.9933, 1.0100, 1.0267, None, 0.0, 0.010_03,
         "1.5 million km anti-sunward.  A halo orbit there is chosen so the "
         "spacecraft never enters Earth's umbra, which is why JWST and Gaia "
         "are there: continuous sun, continuous cold-side view, no thermal "
         "cycling at all.  Eclipse fraction is 0 by construction of the orbit, "
         "not by luck.  The 0 excludes both Earth and Moon shadows, for a generic eclipse-free halo or Lissajous orbit rather than one mission's: JWST's design avoids Earth and Moon eclipses for its whole mission (NASA Webb FAQ), and Gaia's Lissajous orbit is not affected by Earth eclipses (ESA Gaia operations) (General_Research rc-746)."),
    _env("Cislunar NRHO (Gateway)", "cislunar",
         0.9833, 1.0000, 1.0167, 157.4, 0.01, 0.002_57,
         "6.56-day near-rectilinear halo orbit (Whitley & Martinez 2016).  The "
         "orbit is selected for near-continuous illumination; eclipses are "
         "rare and under 90 minutes.  The reference is Gateway's 9:2 L2 Southern NRHO, 6.56 days on average, whose lunar eclipses 'last less than 90 minutes' and whose 15-year trajectory avoids Earth eclipses but for two partial events in years 14 and 15 (McGuire, McCarty & Burke, NASA/TM-2020-220481, sec. 3.1, p. 5).  0.01 is one sub-90-minute lunar eclipse per orbit, rounded (90 min / 6.56 d = 0.0095), not a duty average over the 15 years, and leaves those two Earth eclipses out (General_Research rc-747).  Cheap to hold, cheap to power - the same "
         "two properties that make it the cislunar depot orbit in "
         "DELTA_V_REFERENCE.  Its max_earth_range_au, 0.00257 AU (384,467 km), "
         "is the nominal Earth-Moon distance (NASA Moon Fact Sheet, semimajor "
         "axis 384,400 km), not a maximum, and the three lunar rows below share "
         "it: the Moon's representative apogee is 405,500 km, and at departure "
         "from this NRHO the Earth range is 418,742 km, 8.9% above the column "
         "(NASA/TM-2020-220481, Table 6-2, p. 18), 1.397 s one way against "
         "1.282 (General_Research rc-898)."),
    _env("Low lunar orbit (100 km)", "cislunar",
         0.9833, 1.0000, 1.0167, 1.965, 0.40, 0.002_57,
         "118-min period, ~40% of it behind the Moon.  0.40 is the zero-beta-angle case for a circular 100 km orbit with a cylindrical shadow, asin(1737.4 / 1837.4) / pi = 0.3945 on the NASA Moon Fact Sheet's 1,737.4 km mean radius; at higher beta angles it falls, so this is a worst-case scenario, not an average (General_Research rc-744).  Worse than LEO for both "
         "dark period and duty cycle, and unlike LEO there is no atmosphere "
         "below to drag a dead spacecraft down: LLO orbits are also unstable "
         "against lunar mascons and need station-keeping.  Earth range is the "
         "nominal Earth-Moon distance, not a maximum (General_Research rc-898)."),
    _env("Lunar surface (equatorial)", "moon_surface",
         0.9833, 1.0000, 1.0167, 708.7, 0.50, 0.002_57,
         "The 29.53-day synodic day, half of it night: a 354-HOUR dark period. "
         "At 100 W that is 35.4 kWh of storage, which at the 104 usable "
         "Wh/kg in OPERATIONAL_COSTS is 341 kg of battery to keep a 100 W load "
         "alive through one night.  This single row is the reason lunar surface "
         "power architectures reach for fission rather than for solar.  Mass "
         "7.346e22 kg, mean radius 1,737.4 km (NASA Moon Fact Sheet).  Earth "
         "range is the nominal Earth-Moon distance, not a maximum "
         "(General_Research rc-898).",
         mass_kg=7.346e22, mean_radius_m=1_737_400.0),
    _env("Lunar surface (polar ridge)", "moon_surface",
         0.9833, 1.0000, 1.0167, 708.7, 0.14, 0.002_57,
         "A peak of near-eternal light on the Shackleton or de Gerlache rim: "
         "~86% illumination over a year, worst continuous darkness of a few "
         "days rather than a fortnight (LRO LOLA illumination modelling, "
         "Mazarico et al. 2011).  The reason every lunar south-pole "
         "architecture wants the same handful of ridges - and note that the "
         "ICE is in the crater below, permanently shadowed, so the power and "
         "the water are not in the same place.  For Site 1 on the "
         "Shackleton-de Gerlache ridge, LOLA modelling gives 67-71% average "
         "illumination and 13-22 day worst shadows at 1 m above the surface, "
         "83-89% and 4-8 days at 5 m (Barker et al. 2021, PSS 203, Table 2, "
         "1st- and 99th-percentile figures across its regions of interest).  "
         "The 0.14 sits inside the 5 m case, so the row is a SCENARIO for an "
         "array about 5 m up on a good site; at 1 m the eclipse fraction is "
         "about twice it.  The 99.2 h dark period is 0.14 of the synodic day, "
         "a cycle-equivalent, where the worst continuous shadow at 5 m is "
         "4-8 days (General_Research rc-335).  Earth range is the nominal "
         "Earth-Moon distance, not a maximum (General_Research rc-898).",
         mass_kg=7.346e22, mean_radius_m=1_737_400.0),

    # THE 0.50 ON EVERY SMALL BODY (the low-dv NEA, Bennu, Ryugu, Eros, Didymos,
    # the three main-belt bins, Ceres, Psyche and the Trojans) is a SCENARIO:
    # cycle_period_hr is the rotation period standing in for a surface solar
    # day, and half of it dark is an equatorial site on a body with no axial
    # tilt, averaged over a rotation.  Latitude, obliquity, shape and
    # topography move it: on Vesta the Sun is "typically seen about half the
    # time in the tropics", and annual mean visibility runs 0.363-0.566 across
    # the body (Stubbs & Wang 2012, Icarus 217, sec. 5.1, p. 275), one body
    # and not a population (General_Research rc-745).
    # ═════════════════════════════════════════════════════════════════════════
    # Near-Earth objects.  All four named ones have had a spacecraft at them,
    # so their masses and radii are measured rather than inferred.
    # ═════════════════════════════════════════════════════════════════════════
    _env("Near-Earth asteroid (low-dv class)", "neo",
         1.0000, 1.2000, 1.5000, 8.0, 0.50, 2.5167,
         "The accessibility class DELTA_V_REFERENCE prices at 4,500 m/s: "
         "Earth-like orbit, low eccentricity, low inclination (Elvis et al. "
         "2011, arXiv:1105.4152).  Generic row - distance is the class, not a "
         "body, and the flux band between perihelion and aphelion is a factor "
         "of 2.25.  The 1.0-1.5 AU band and 1.2 AU mean are this table's scenario class bounds for an Earth-like orbit, not a population summary: Elvis et al.'s six lowest-delta-v examples have semi-major axes of 1.027-1.093 AU (Table 1) (General_Research rc-750)."),
    _env("101955 Bennu", "neo",
         0.8969, 1.1264, 1.3559, 4.296, 0.50, 2.3726,
         "OSIRIS-REx target, sampled 2020, 121.6 g returned to Utah in 2023 - "
         "the best-characterised carbonaceous asteroid there is, and the "
         "closest thing this dataset has to a validated mining site.  Mass "
         "7.329e10 kg, mean radius 244.5 m (Lauretta et al. 2019, Nature).  "
         "The derived 0.20 m/s escape velocity is the whole problem with "
         "operating there: a tossed pebble leaves.  Under review: the OLA "
         "shape model gives a 242.22 m mean radius (Daly et al. 2020, Sci. "
         "Adv. 6, Table 1), 0.93% below, though its text puts OLA 41 cm "
         "below SPC; the definition is unresolved (General_Research rc-333).  "
         "Perihelion, semimajor axis and aphelion are Lauretta et al. 2015 "
         "(MAPS 50) Table 2, JPL solution 85, epoch 2011 January 1.0 TDB "
         "(0.89689436 / 1.126391026 / 1.355887692 AU), rounded; solar flux is "
         "taken at the semimajor axis and the Earth range is the two "
         "aphelia summed, a geometric upper bound (General_Research rc-932).",
         mass_kg=7.329e10, mean_radius_m=244.5),
    _env("162173 Ryugu", "neo",
         0.9633, 1.1896, 1.4159, 7.633, 0.50, 2.4326,
         "Hayabusa2 target, sampled 2019, 5.4 g returned 2020.  Mass 4.50e11 "
         "kg, mean radius 448 m (Watanabe et al. 2019, Science).  A rubble "
         "pile like Bennu.  Its returned samples resemble Ivuna-type (CI) "
         "carbonaceous chondrites and hold about 6.8 wt% water, nearly all of it "
         "structural OH in hydrated minerals, not free or extractable water "
         "(Yokoyama et al. 2023, Science 379, eabn7850).  That is the empirical "
         "basis for water being present, not for a resource yield or its "
         "extraction cost; Watanabe et al. predates the return and gives only "
         "the physical parameters (General_Research rc-545).  Perihelion, "
         "semimajor axis and aphelion are Wada et al. 2018 (PEPS 5:82) Table "
         "1, p. 3, JPL Horizons data of 2017-05-16 (0.963308109 / 1.189600822 "
         "/ 1.4158935346 AU), rounded; solar flux is taken at the semimajor "
         "axis and the Earth range is the two aphelia summed, a geometric "
         "upper bound (General_Research rc-933).",
         mass_kg=4.50e11, mean_radius_m=448.0),
    _env("433 Eros", "neo",
         1.1334, 1.4583, 1.7832, 5.270, 0.50, 2.7999,
         "NEAR Shoemaker orbited it for a year and landed on it in 2001.  Mass "
         "6.687e15 kg (Yeomans et al. 2000, Science 289, Table 1), mean "
         "radius 8.42 km, the radius of a sphere with Yeomans's 2503 km3 "
         "shape-model volume (8,423 m).  "
         "Four orders of magnitude more massive than Bennu, and the derived "
         "10.3 m/s escape velocity is the difference between anchoring and "
         "merely parking - the largest S-type in easy reach.  The derived "
         "surface gravity and escape speed are nonrotating-sphere "
         "benchmarks, not local values: on the real shape, effective surface "
         "gravity runs 2.4-5.5 mm/s2, 4.6 area-averaged (Thomas et al. 2002, "
         "Icarus 155, Table I), and escape along the local normal 3.1-17.2 "
         "m/s (Yeomans et al. 2000); the spherical 6.3 mm/s2 is 14% above "
         "that local maximum (General_Research rc-890).",
         mass_kg=6.687e15, mean_radius_m=8_420.0),
    _env("65803 Didymos", "neo",
         1.0133, 1.6427, 2.2721, 2.260, 0.50, 3.2888,
         "DART hit its moonlet Dimorphos in 2022 and moved it, and Hera "
         "is there in 2026 to measure what that did: ESA dates a Hera "
         "stereo pair of Didymos to 6 November 2026, from 29.7 km (ESA "
         "Hera mission update, 19 Nov 2026; General_Research rc-884).  Primary "
         "mass 5.257e11 kg: the DART-era binary mass, (5.3 ± 0.2)e11 kg "
         "(Naidu et al. 2024, in Richardson et al. 2024, PSJ, Table 2, p. 3), "
         "less Dimorphos's ~4.3e9 kg (Daly et al. 2023, Nature, Table 1); "
         "the subtraction is this row's.  Mean radius 365 m, half the 730 ± "
         "17 m volume-equivalent diameter (Barnouin et al. 2024, same "
         "table).  Until data contract 1.30.0 the row carried 5.28e11 kg and "
         "390 m, the pre-encounter NASA table's total system mass, (5.278 ± "
         "0.54)e11 kg, and 780 m primary diameter (Patterson 2019, NTRS) "
         "(General_Research rc-596, rc-883).  Perihelion, semimajor axis and "
         "aphelion are ESA NEOCC's solution at MJD 61200, computed 2026-07-30 "
         "(1.013349 / 1.64271 / 2.27207 AU), rounded; until 1.30.0 they were "
         "1.0128 / 1.6443 / 2.2758 AU with no solution cited.  Solar flux is "
         "taken at the semimajor axis and the Earth range is the two aphelia "
         "summed, a geometric upper bound (General_Research rc-931).  ⚠️  The 2.26-hour rotation "
         "puts its equator within a few percent of the spin barrier, so "
         "effective gravity there is near zero and the derived escape velocity "
         "is an upper bound.  A factor of 5 in flux between perihelion and "
         "aphelion, the widest band in this table.",
         mass_kg=5.257e11, mean_radius_m=365.0),

    # ═════════════════════════════════════════════════════════════════════════
    # Mars system
    # ═════════════════════════════════════════════════════════════════════════
    _env("Mars 1-sol staging orbit", "planet_orbit",
         1.3814, 1.5237, 1.6660, 24.62, 0.05, 2.6827,
         "The 250 x 33,793 km elliptical orbit NASA DRA 5.0 parks a Mars "
         "vehicle in, and the destination DELTA_V_REFERENCE prices at 4,500 "
         "m/s from LEO.  Most of the period is spent near apoapsis in "
         "sunlight, so the eclipse fraction is small and orientation-dependent; "
         "0.05 is representative rather than fixed: a SCENARIO with no orbit-plane, season or averaging basis.  DRA 5.0 (SP-2009-566, printed p. 22) gives only the orbit's dimensions (General_Research rc-743)."),
    _env("Mars surface (mid-latitude)", "planet_surface",
         1.3814, 1.5237, 1.6660, 24.66, 0.50, 2.6827,
         "The sol is 24.66 h, NASA's mean solar day of 24.6597 h (Mars Fact Sheet), so the night is a manageable 12 - the one "
         "planetary surface in this table where solar power is routine.  "
         "⚠️  What this row does NOT carry is the atmosphere.  Its solar "
         "flux and array mass factor are top-of-atmosphere, Sun-normal "
         "figures from distance alone.  At the ground, Appelbaum & Flood "
         "give Viking 1's (22.3 N) daylight-average horizontal irradiance as "
         "250, 292 and 308 W/m2 at optical depths 0.65, 0.4 and 0.5, or "
         "139-162 W/m2 over the whole sol (NASA TM-102299, Table IV); panel "
         "output needs a site, solar angle, opacity, orientation and "
         "averaging interval that this row does not have (General_Research "
         "rc-1006).  Dust: in July 2007 storms blocked 99% of direct "
         "sunlight at Opportunity, whose arrays fell from about 700 Wh a sol "
         "to 128 (JPL); the 2018 global storm left it 21 Wh on sol 5111, 10 "
         "June, and NASA declared the mission over on 13 February 2019 "
         "(General_Research rc-1007).  Size for the storm, not for the geometry.  Mass 6.4169e23 kg, mean radius "
         "3,389.5 km (NASA Mars Fact Sheet).  The 0.50 is a typical mid-latitude mission's, about 50% of a ~25 h cycle under illumination (Rucker, Mars Surface Power Generation Challenges and Considerations, NASA NTRS 20230015763, p. 2), and the 12.33 h dark period follows from it: a mid-latitude scenario, not a value for every latitude and season (General_Research rc-751).",
         mass_kg=6.4169e23, mean_radius_m=3_389_500.0),
    _env("Phobos", "moon_surface",
         1.3814, 1.5237, 1.6660, 7.653, 0.50, 2.6827,
         "Tidally locked, 7.65-h orbit and rotation: the NASA Mars Fact Sheet gives sidereal orbital and rotation periods of 0.31891 d each, 7.6538 h.  The 0.50 is a surface-night scenario; eclipses by Mars are not counted, and no site or orientation average is modelled (General_Research rc-752).  Mass 1.063725e16 kg, "
         "from Mars Express's GM of (7.09962 +/- 0.00197) x 10^5 m3/s2, 3 "
         "sigma (Guo et al. 2026, MNRAS 548, stag578, Table 3), over G = "
         "6.67430e-11; 1.0659e16 kg, an estimate, until data contract 1.26.0 "
         "(General_Research rc-331).  JPL's satellite table gives GM 0.0007087 "
         "km3/s2, 1.0618e16 kg, on an older ephemeris.  Mean radius 11.08 "
         "km, the equivalent-volume sphere of Ernst et al.'s SPC shape model "
         "(2023, Earth Planets Space 75:103, Table 5, ± 0.04 km), the "
         "volume-equivalent convention the other small bodies here use; until "
         "data contract 1.30.0 it was 11.267 km, Quillen et al. 2020's Table 1 "
         "figure, of unstated derivation (General_Research rc-587).  The NASA Mars Fact "
         "Sheet gives 10.6e15 kg and axes 13.0 x 11.4 x 9.1 km (geometric mean "
         "11.05 km).  Willner, Shi & Oberst 2014 (Planet. Space Sci. 102) give "
         "a mean radius of 10.993 km from their degree-45 shape model and a "
         "volume of 5,742 km3 (11.11 km for a sphere of equal volume), and use "
         "the radio-science GM of 0.7127e-3 km3/s2 (Andert et al. 2011), which "
         "is 1.0678e16 kg.  The row's radius sits between those two.  The "
         "derived 11.3 m/s escape velocity and a Mars-orbit position make it "
         "the cheapest large mass in the Mars system to work from - the "
         "argument behind every Phobos-first mission architecture.",
         mass_kg=1.063725e16, mean_radius_m=11_080.0),

    # ═════════════════════════════════════════════════════════════════════════
    # Main belt.  Where the mass is, and where solar power stops being easy.
    # ═════════════════════════════════════════════════════════════════════════
    _env("Main belt, inner edge", "main_belt",
         2.0600, 2.2000, 2.5000, 8.0, 0.50, 3.5167,
         "The 3:1 Kirkwood gap at 2.5 AU is the outer bound of the inner belt. "
         "Array mass per watt is already 4.8x the 1 AU figure here.  The three main-belt bands are this table's scenario bins, edged at the 3:1 and 2:1 Kirkwood gaps and the 2.7 AU DELTA_V_REFERENCE point, not population quantiles (General_Research rc-749)."),
    _env("Main belt, mean", "main_belt",
         2.2000, 2.7000, 3.2000, 8.0, 0.50, 4.2167,
         "The 10,500 m/s destination in DELTA_V_REFERENCE, quoted at 2.7 AU. "
         "7.3x the array mass per watt of a 1 AU mission for the same "
         "electrical power, and a 35-minute one-way light time: the two "
         "numbers that make main-belt mining an autonomy problem before it is "
         "a propulsion problem."),
    _env("1 Ceres", "main_belt",
         2.5578, 2.7660, 2.9773, 9.074, 0.50, 3.9940,
         "Dawn orbited it 2015-2018.  Mass 9.3835e20 kg (NASA PDS Small Bodies "
         "Node, 1 Ceres target context v1.2), mean radius 469.73 km, the "
         "equivalent spherical radius R of the Dawn Final shape (Raymond & "
         "Roatsch, Ceres Coordinate System Description, 2018, Table 1); "
         "Russell et al. 2016 (Science) gave 9.384e20 kg and 469.7 km at "
         "their precision (General_Research rc-875) - a third of the belt's entire mass "
         "in one object, water-rich, and with a 516 m/s escape velocity that "
         "makes it the only main-belt body in this table where leaving costs "
         "real propellant.",
         mass_kg=9.3835e20, mean_radius_m=469_730.0),
    _env("16 Psyche", "main_belt",
         2.5136, 2.9230, 3.3287, 4.196, 0.50, 4.3454,
         "The Psyche mission arrives 2029.  Mass (2.399 +/- 0.025)e19 kg, 1 "
         "sigma, from GM 1.601 +/- 0.017 km3/s2 by high-precision astrometry "
         "including Gaia FPR (Farnocchia et al. 2024, AJ 168:21, Table 2; "
         "General_Research rc-332).  Until data contract 1.26.0 it was 2.29e19 "
         "kg, the Kretlow (2020) SiMDA value as Kretlow 2022 (A&A 668:A141) "
         "Table 2 lists it; Siltala & Granvik 2021 give GM 1.482 ± 0.052 "
         "km3/s2, i.e. 2.22e19 kg.  Mean radius ~111 km, from the 222 ± 4 km "
         "volume-equivalent diameter Siltala & Granvik adopt (Ferrais et al. "
         "2020).  Present because it is the body most "
         "often named as a metal resource; ⚠️  the '$10 quintillion' framing "
         "that follows it around is a spot price multiplied by a mass, which "
         "is not a market, and nothing in this dataset supports it.",
         mass_kg=2.399e19, mean_radius_m=111_000.0),
    _env("Main belt, outer edge", "main_belt",
         3.0000, 3.2000, 3.5000, 8.0, 0.50, 4.5167,
         "Past the 2:1 Kirkwood gap.  10.2x the array mass per watt of 1 AU, "
         "and blackbody equilibrium is down to 156 K - the distance at which "
         "solar electric propulsion stops being the obvious choice and nuclear "
         "electric starts to be."),
    _env("Jupiter Trojans (L4/L5)", "trojan",
         4.9000, 5.2044, 5.5000, 10.0, 0.50, 6.5167,
         "Lucy is touring them through 2033.  27x the array mass per watt of 1 "
         "AU, a 54-minute one-way light time, and 122 K.  Included as the "
         "boundary case: this is where 1/r² stops being a penalty you pay and "
         "becomes an architecture you change.  5.2044 AU is a Jupiter semi-major-axis figure used as the swarm's distance, and 4.9-5.5 AU are scenario bounds, not a catalog query of Trojan perihelia and aphelia; neither has a recorded source (General_Research rc-748)."),

    # ═════════════════════════════════════════════════════════════════════════
    # Inside 1 AU.  The factor runs the OTHER way here.
    # ═════════════════════════════════════════════════════════════════════════
    _env("Venus orbit", "planet_orbit",
         0.7184, 0.7233, 0.7282, 3.30, 0.40, 1.7449,
         "1.9x the flux of Earth orbit, so 0.52x the array mass per watt - the "
         "reason a solar-electric spacecraft gains, not loses, on an inner "
         "gravity-assist leg.  ⚠️  The array is smaller and the RADIATOR is "
         "bigger; this table gives the first and not the second.  The 3.30 h cycle is close to Magellan's initial near-polar orbit of 3 h 15 min (NASA NSSDCA, Magellan Mission Plan) and the 0.40 is an unsourced scenario: no orbiter's season-by-season geometry is modelled, and the row is a planetary orbit, not the heliocentric leg the note above describes (General_Research rc-742)."),
    _env("Mercury orbit", "planet_orbit",
         0.3075, 0.3871, 0.4667, 12.0, 0.15, 1.4834,
         "6.7x Earth's flux and a 0.15x array factor, which MESSENGER and "
         "BepiColombo both answer by pointing the arrays AWAY from the Sun: "
         "past about 3 solar constants the limit is cell temperature, not "
         "cell area, and this column stops describing the design.  The end of "
         "the range where 1/r² is the whole story.  The 12.0 h cycle is MESSENGER's nominal 12-h orbit (McNutt et al. 2012, Acta Astronautica, p. 2); its 88-day year held one long and one short eclipse season (p. 3), so the 0.15 is a scenario average with no derivation (General_Research rc-742)."),
]

say("OK  Environment reference loaded - %d destinations"
    % len(ENVIRONMENTS_REFERENCE))
