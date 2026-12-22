# -*- coding: utf-8 -*-
"""Propellant reference table: 41 systems, with storage class, tankage
derivation, thruster devices and the fuel/oxidiser blend helper.

Extracted verbatim from economicspace modules/transportation.py, pipeline_version 1.14.0,
commit b0b18b2de301653ee23de1bd3779867ae5b617a1 (2026-09-04).
"""

from typing import List

import numpy as np
import pandas as pd

from ._log import say
from .units import G0_M_S2
from .vehicles import band_centre

# ─────────────────────────────────────────────────────────────────────────────
# PROPELLANT REFERENCE TABLE
# ─────────────────────────────────────────────────────────────────────────────
# Each entry describes a propellant SYSTEM as actually used.  For bipropellants
# the listed values are the COMBINED mixture (oxidiser + fuel), weighted by
# the stage's typical oxidiser-to-fuel mass ratio.  This is what matters for
# the rocket equation, since the rocket spits out the combined mass.
#
# Vacuum Isp (s) is the interplanetary-relevant value; sea-level Isp is
# lower and only matters for the first stage of a launch vehicle (already
# baked into LAUNCH_VEHICLES_REFERENCE's $/kg-to-orbit).
#
# Density (kg/L) is the bulk combined density of fuel + oxidiser at storage
# conditions, weighted by mass.  Used for tank-sizing in Module 4.
#
# Cost (USD/kg) is the COMBINED cost of mixed propellant.  Live commodity
# prices (kerosene via heating oil, methane via natural gas) fill these
# from yfinance where applicable; the rest are OTC specialty-gas quotes.

# ─── LOW-THRUST Δv PENALTY  (v1.3.0) ─────────────────────────────────────────
# The rocket equation is indifferent to thrust, but trajectories are not.  A
# high-Isp electric stage cannot perform the impulsive burns the reference Δv
# table assumes: with milli-newton thrust it spirals, and a spiral is strictly
# more expensive in Δv than the equivalent impulsive manoeuvre.
#
#   • Escaping from LEO impulsively costs ~3.2 km/s.  Spiralling out costs
#     ~7 km/s, essentially the whole LEO orbital velocity, because thrust
#     is applied against a continuously rotating velocity vector.
#   • Interplanetary low-thrust transfers land in the same territory, running
#     ~1.3-2× the impulsive Δv depending on thrust-to-mass.
#
# `dv_penalty_factor` multiplies the mission Δv when Module 4 evaluates that
# propellant.  Without it, electric propulsion wins the payload cascade on an
# impulsive Δv budget it cannot actually fly.  1.5 is a mid-range figure; it
# does not capture the OTHER low-thrust cost, which is trip time, a spiral
# adds months to years that this pipeline's duration model does not yet see.
# 1.5 is a SCENARIO PROXY, applied to every leg alike.  The one numeric anchor
# is Earth escape: ~3.2 km/s impulsive against 5-6 km/s for typical low-thrust
# solutions, 1.56-1.88x, and ~7.5 in the infinite-low-thrust limit (Woodcock
# 2000, NTRS 20000085870, p. 7); heliocentric legs have no matched comparison
# here (General_Research rc-361).
_LOW_THRUST_DV_PENALTY = 1.5

_REF_YEAR_PROP = 2026

# ─── STORAGE CLASS AND TANKAGE MASS  (v1.9.0) ────────────────────────────────
# Until v1.9.0 this table computed `density_kg_per_L`, exported it, and nothing
# ever used it.  That is not a cosmetic gap: the mass a tank adds scales with
# the VOLUME it encloses, not with the propellant mass inside it, so leaving it
# out hands the low-density propellants a free ride.  LH2 is 0.0708 kg/L
# against kerolox at 1.015, fourteen times the volume per kilogram burnt (and,
# once the deep-cryogen class multiplier below applies, about twenty times the
# tank), and the model was awarding hydrolox its 452 s with no volumetric
# penalty at all.
# It is the same failure shape as the v1.10.0 electric stage: a mass in the
# rocket equation with no line anywhere else.
#
# `storage_class` is the taxonomy, and it is what decides how a kilogram is
# actually held:
#
#   deep_cryogen      LH2 at 20 K.  Thick MLI, vapour-cooled shields, the
#                     worst boil-off of anything that flies.
#   mild_cryogen      LOX 90 K / LCH4 112 K / LAr 87 K.  One thermal system
#                     serves oxidiser and fuel, the methalox argument.
#   storable_liquid   Hypergols, hydrazine, HTP, ionic liquids.  Room
#                     temperature, indefinitely.
#   benign_liquid     Water.  Storable, non-toxic, freezes rather than boils,
#                     and the only class this pipeline can MAKE on site.
#   supercritical_gas Xe / Kr / GN2 in a COPV.  Tank mass is set by storage
#                     pressure, not by insulation.
#   sublimating_solid Iodine, PTFE, liquid-metal reservoirs.  Near-ambient
#                     pressure, so the tank is almost free; this is iodine's
#                     entire pitch.
#   solid_motor       APCP.  The "tank" is a loaded case that also takes
#                     chamber pressure and thrust.
#   propellantless    Sails and tethers.  No tank at all.
#
# ── Deriving kg of tank per litre ────────────────────────────────────────────
# A thin-walled sphere at internal pressure p has hoop stress σ = p·r/2t, so
# t = p·r/2σ and
#
#     m_tank = 4πr²·t·ρ_mat = 2πr³·p·ρ_mat/σ = 1.5 · p · V / (σ/ρ)_mat
#,
# exactly proportional to volume, independent of size.  For a low-pressure
# liquid tank the ullage pressure term alone underpredicts (bosses, baffles,
# PMDs, mounts and thrust structure are not pressure-driven), so the base
# figure is taken from flight articles rather than from the formula:
#
#     Shuttle ET          26,535 kg dry / 2,058,000 L  = 0.0129 kg/L
#     Falcon 9 stage 2    ~3,500 kg struct / 105,900 L = 0.033  kg/L
#     Centaur III         ~1,880 kg struct /  54,000 L = 0.035  kg/L
#
# Only the ET figure is sourced: NASA SP-2009-4012, Table 2-86 (SLWT inert
# 26,535 kg; LOX 553,963 L + LH2 1,515,461 L gives 0.01282, 0.6% below).  The
# Falcon 9 and Centaur III figures have no recorded source, and every
# numerator is inert or structural mass, not a tank shell (rc-585).
# 0.025 kg/L sits between the ET (which is a big dumb tank, so cheap per litre)
# and the two upper stages (which carry avionics and thrust structure in the
# figures above).  Class multipliers are then anchored one article each; see
# _STORAGE_CLASS_TANK_MULT.
#
# ⚠️  SOFT, and it errs the safe way.  Real tank mass is the pressure term
# (∝ V, exact) plus insulation and minimum-gauge terms (∝ area, so ∝ V^⅔).
# Collapsing both into ∝ V therefore OVERSTATES the penalty on a very large
# tank and understates it on a very small one.  NASA's large NTP studies get
# an LH2 tank down near 12-15% of propellant mass at ~38 t of hydrogen; this
# model gives ~53% because its stages hold tonnes, not tens of tonnes.  The
# direction is deliberate: the propellants that most want a generous tank
# model are the speculative ones, and this pipeline does not exist to
# manufacture viability for them.
_TANK_BASE_KG_PER_L = 0.025

# Burst performance factor PV/W for a flight-qualified composite-overwrapped
# pressure vessel, ~40 km (× g0 = 392 kJ/kg).  Standard COPV figure of merit;
# NASA-STD-(I)-5019 class hardware.  Burst is taken at 1.5 × operating.
_COPV_PERFORMANCE_J_PER_KG = 392_000.0

# Xenon's tank, as FLOWN rather than derived (data contract 1.32.0; owner's
# decision).  Dawn carried 425 kg of xenon in a 21.6 kg tank, 0.051 kg per kg
# (Valentian, US 8,893,514 B2, column 1, which puts communications satellites'
# xenon tanks at 10 to 13%).  The COPV relation above gives 0.0205 at 10 MPa,
# two and a half times lighter than the lightest xenon tank that figure set
# reports: it is a vessel at its burst limit, with no liner, boss or mount.
# Argon, krypton and nitrogen keep the relation, because no flown tank of
# theirs has been found; theirs are optimistic by the same omissions, so a
# comparison of xenon with them favours THEM, by an amount nothing here
# measures.
_XENON_TANK_KG_PER_KG = 0.051

# Passive boil-off for LIQUID argon, %/day.  Derived from the LOX rate already
# in this table rather than asserted, because the whole point of the v1.10.0
# argon split is that a cryogen has to pay what a cryogen costs.
#
# The kerolox row is 0.015%/day and its own comment says why: RP-1 is storable
# and only the LOX half boils, weighted by the mix ratio.  At O/F 2.30 the LOX
# mass fraction is 2.30/3.30 = 0.697, so LOX alone is 0.015/0.697 = 0.0215%/day.
#
# Scaling that to argon at the same tank and the same MLI, boil-off is heat leak
# over the energy it takes to boil the contents, so two ratios:
#
#   heat leak        ∝ ΔT     (300 − 87.3) / (300 − 90.2)      = 1.014
#   energy to boil   ∝ ρ·h_fg  (1.141 × 213.1) / (1.395 × 161.1) = 1.082
#
# giving 0.0215 × 1.014 × 1.082 = 0.0236, rounded to 0.024%/day.  Argon boils
# slightly FASTER than oxygen: 3 K colder, and its latent heat per litre is 8%
# lower.  Over a four-year hold that is a factor of 1.41 on the return
# propellant, small next to hydrolox's 2.1, and not nothing.
_LAR_BOILOFF_PCT_PER_DAY = 0.024

# ─────────────────────────────────────────────────────────────────────────────
# THRUSTER SYSTEMS  (v1.10.0), the DEVICE, as distinct from the propellant
# ─────────────────────────────────────────────────────────────────────────────
# PROPELLANTS_REFERENCE has always been half a propellant table and half a
# propulsion-system table, `isp_vac_s`, `restartable` and `dv_penalty_factor`
# are properties of the DEVICE, not of the chemical.  What it never carried was
# anything about whether the device can be built at the size this pipeline
# flies, and that omission ran one way:
#
#     Module 4 sized an electric stage by POWER alone.  Buy enough kilowatts
#     and any entry in the table became a cargo tug.
#
# So a full cislunar run had a third of its winning missions on PULSED PLASMA
# THRUSTERS and a quarter on ELECTROSPRAY; devices that have flown, and have
# flown producing MICRONEWTONS.  EO-1's PPT was 860 µN.  LISA Pathfinder's
# colloid thrusters were 5-30 µN each.  The pipeline was asking them for ~10 N.
#
# Note the asymmetry this closes, and it is the same one the user spotted:
# LAUNCH is modelled as an integrated vehicle with a payload it can actually
# lift, while IN-SPACE propulsion was modelled as a bare specific impulse.  One
# side had a capacity limit and the other did not.
#
# Two columns fix it, and neither is a threshold; the mass does the work, the
# same way propellant tankage disqualifies low-density propellants without
# anyone naming a cutoff:
#
#   thruster_kg_per_n   Thruster-head mass per newton of thrust.  Module 4
#                       derives the thrust its mission needs (T = ṁ·ve, which
#                       is just momentum flux and owes nothing to efficiency)
#                       and multiplies.  A device that makes µN per kilogram
#                       reports thousands of tonnes of thruster and dies in the
#                       rocket equation.  No cutoff, no judgement call.
#
#   thruster_efficiency Total thrust efficiency, replacing the single global
#                       0.60 that every electric row shared.  This one is
#                       nearly as decisive as the mass: a PPT converts about
#                       8% of its input into jet power against a gridded ion
#                       thruster's 70%, so it needs ~9x the array for the same
#                       thrust, and the array is mass too.
#
# `thrust_scaling` records WHY a device lands where it does, and it is the real
# physical divide:
#
#   continuous   Thrust comes from a plasma discharge or a beam whose area you
#                can enlarge.  Scaling up means building a BIGGER device, so
#                kg/N stays roughly flat with size and lands at 6-90 kg/N
#                across every mature technology here.
#   replicated   Thrust comes from discrete emitters, needles or pulses.
#                Scaling up means building MORE devices, so kg/N is fixed by
#                the single unit and never improves: 2,500-10,000 kg/N.
#                Accion's own literature puts a cargo-scale electrospray at
#                "millions of emitters"; that sentence was already in this
#                table's notes field and nothing read it.
#
# Every figure below is thruster HEAD mass over demonstrated thrust, from a
# flight or ground article.  The PPU is separate and scales with power; see
# the "Power processing unit specific mass" ops row, because a PPU is a power
# converter and does not care what it is feeding.
#
# ⚠️  The replicated figures are deliberately GENEROUS to the technology.
# Electrospray is entered at 10,000 kg/N when ST7-DRS heads work out nearer
# 20,000-100,000; the conclusion does not depend on which end you take, and
# taking the favourable end means nobody can claim the result was engineered.
#
# ⚠️  Iodine is the judgement call in this table, and it matters because iodine
# wins most of the catalog.  Its only FLIGHT unit is ThrustMe's 1.1 mN cubesat
# thruster, which works out near 1,100 kg/N, but that is a scale artifact of a
# 1U device, not a property of iodine.  Iodine runs in Hall and gridded
# thrusters whose bodies are the same hardware xenon uses; what it genuinely
# costs is a heated feed line and corrosion-tolerant materials.  So it is
# entered as Hall-class mass with a penalty (60 against xenon Hall's 30), and
# `status` cannot express that its cargo-scale heritage is ground-test only.
# If you want to be harsh with iodine, this is the number to move, but move it
# for a reason, and record the reason.
_THRUSTER_SYSTEMS = {
    # name fragment           kg/N     η     scaling        anchor
    "Xenon  (Hall / ion)":      (54.0, 0.70, "continuous"),  # NEXT PM1 12.7 kg / 236 mN, a predecessor proxy for NEXT-C (rc-656); 70% total
    "Krypton  (Hall)":          (35.0, 0.45, "continuous"),  # SPT-140 body; Kr ~85% of Xe thrust and ~10 pts less efficient are ASSUMPTIONS, the modified SPT-140PM paper a comparator only (rc-658)
    "Argon  (Hall / ion)":      (40.0, 0.40, "continuous"),  # same body again; Ar lower still
    "Argon  (Hall / ion, cryogenic)": (40.0, 0.40, "continuous"),
    "Iodine  (Hall / gridded)": (60.0, 0.45, "continuous"),  # see the iodine caveat above; a scale-up SCENARIO: the flown NPT30-I2 is 1.2 kg with propellant at ~1.3 mN, ~923 kg/N for the whole CubeSat system (Rafalskyi et al. 2021, pp. 412-413) (rc-573)
    "Water  (gridded ion / ECR)": (80.0, 0.35, "continuous"),  # ECR ion; water is hard to ionise cleanly
    "Water  (electrothermal / resistojet)": (10.0, 0.75, "continuous"),  # resistojet: high thrust density, low Isp
    "Hydrazine arcjet":         ( 6.0, 0.35, "continuous"),  # Aerojet: MR-509 1.4 kg with cable at 213-254 mN, MR-510 1.6 kg with cable at 222-258 mN (6.2 kg/N at its top); 6.0 is a rounded SCENARIO (rc-958)
    "Mercury ion  (RETIRED)":   (54.0, 0.65, "continuous"),  # gridded-ion class
    "Nuclear electric  (NEP, xenon)": (54.0, 0.70, "continuous"),
    "VASIMR  (argon, variable Isp)":  (53.0, 0.50, "continuous"),  # ~300 kg / 5.7 N, no recorded source or mass boundary (rc-661)
    "MPD  (lithium magnetoplasmadynamic)": (40.0, 0.40, "continuous"),  # SCENARIO; NASA/TP-20260001499's 200 kg at 1 MWe, 4,000-7,000 s at ~60%, is 6.5-11.4 kg/N, a concept (rc-968)
    # ── Concepts.  UNANCHORED, and they are here so the guard below cannot be
    # satisfied by silence.  Both are gated out of the default search by
    # `operational_propellants_only`; if you ever ungate them, these two
    # numbers are the ones to distrust first.  Direct fusion drive is pinned to
    # Princeton's PFRC-2 sketch (a few newtons from a ~10 t engine).  For
    # antimatter there is no engineering basis whatsoever, so it is given the
    # same figures rather than anything flattering; an unanchored row should
    # never be the reason something wins.
    "Direct fusion drive":      (2_000.0, 0.50, "continuous"),
    "Antimatter-catalysed":     (2_000.0, 0.50, "continuous"),
    # ── Replicated: thrust per EMITTER, so mass is linear in thrust forever ──
    # Electrospray and FEEP moved at data contract 1.31.0 (rc-955, rc-956,
    # rc-953): each efficiency is now computed from one cited thrust, Isp and
    # input-power point, F * Isp * g0 / (2 P), where 0.65 and 0.60 were paired
    # with no point.  The kg/N are whole-module ratios (head, PPU and
    # propellant), which the pipeline's separate PPU term counts again.
    "Electrospray  (ionic liquid)": (4_444.0, 0.18, "replicated"),  # Accion TILE-3: 2 kg wet / 450 µN; 450 µN, 1,650 s at 20 W is 0.182 (NASA SoA 2021, Table 4-8). Was 10,000 and 0.65 (rc-955, rc-956)
    "FEEP  (indium field emission)": (2_500.0, 0.20, "replicated"),  # IFM Nano 0.9 kg wet / 350 µN = 2,571, rounded (0.670 kg dry, 1,914; ENP2018-001 F.1, p. 2) (rc-952); 0.25 mN at 5,000 s on ~30 W is 0.204 (Krejci et al. 2018, p. 3). Was 0.60 (rc-953)
    "PPT  (PTFE pulsed plasma)":     (5_000.0, 0.08, "replicated"),  # head-only SCENARIO below EO-1's integrated 4.95 kg (two heads, energy storage, electronics) at 860 µN s per pulse and 1 Hz, 5,756 kg/N (rc-951); PPT efficiency is 5-13%
}


def _apply_thruster_data(df: pd.DataFrame) -> None:
    """Attach device-level columns to the propellant frame, in place.

    Chemical and propellantless rows get NaN; they are not electric, Module 4
    never sizes a power plant for them, and a number there would imply a
    constraint that does not apply.  Any ELECTRIC row missing from
    `_THRUSTER_SYSTEMS` raises rather than defaulting: a silent default is how
    a micronewton thruster got flown as a cargo tug in the first place.

    "Electric" is tested as `dv_penalty_factor > 1`, which is the SAME test
    Module 4 uses to decide whether to size a power plant (`is_electric` in
    `_evaluate_combo_at_ratio`).  Keying off `type` instead would have let
    `nuclear_electric` through; it is electric propulsion, it draws the
    penalty, and it is not spelled "electric".
    """
    kg_per_n, eff, scaling = [], [], []
    for _, row in df.iterrows():
        name = str(row["name"])
        entry = _THRUSTER_SYSTEMS.get(name)
        if entry is None:
            if float(row.get("dv_penalty_factor", 1.0) or 1.0) > 1.0:
                raise KeyError(
                    f"electric propellant {name!r} has no _THRUSTER_SYSTEMS "
                    f"entry: add one with an anchor rather than letting "
                    f"Module 4 size it on power alone"
                )
            kg_per_n.append(float("nan"))
            eff.append(float("nan"))
            scaling.append(None)
            continue
        kg_per_n.append(entry[0])
        eff.append(entry[1])
        scaling.append(entry[2])
    df["thruster_kg_per_n"]   = kg_per_n
    df["thruster_efficiency"] = eff
    df["thrust_scaling"]      = scaling


# ── ISRU processing energy (data contract 1.23.0) ─────────────────────────────
# `isru_feed_kg_per_kg` says how much water (or rock) a kilogram of propellant
# takes.  It does not say what turning that feed INTO propellant costs, and
# for the rows that use water as it comes, nothing does: a resistojet, a
# water ion thruster and a steam rocket store and burn liquid water, so the
# consumer's water-liberation energy is the whole of it.  Hydrolox is the
# exception, and the largest single energy term in an ISRU mission: the water
# is split and both gases are liquefied, at 20 K and 90 K.
#
# `isru_processing_wh_per_kg` is that energy, in Wh per kg of PROPELLANT MADE,
# on top of liberating the water.  It is electrical, so the consumer sizes
# its power plant on it.  Every ISRU row states a value, and a row with an
# ISRU feed and no entry here RAISES, for the same reason a missing thruster
# figure does: a silent zero is free propellant.  NaN marks a row whose
# processing has no source; every one is gated out of the default search, and
# a consumer must not fly ISRU on it.
#
# Hydrolox, per kg at O/F 6 (1/7 kg H2, 6/7 kg O2):
#   electrolysis     55 kWh/kg H2, the PEM SYSTEM figure (DOE Hydrogen and
#                    Fuel Cell Technologies Office, "Technical Targets for
#                    Proton Exchange Membrane Electrolysis", 2022 status;
#                    51 is the 2026 target, 46 ultimate)        7.86 kWh
#   H2 liquefaction  35 kW for 0.3 kg/h through one 20 K cryocooler, cut by up
#                    to 3x with a 150 K radiator and an intermediate cooler
#                    (W. Johnson, NASA GRC, "Concepts for the Liquefaction of
#                    Hydrogen for In-Situ Operations on the Lunar or Martian
#                    Surface", AIAA ASCEND 2023, NTRS 20230014839, slides 4,
#                    10 and 15): 39 to 117 kWh/kg H2             5.56 to 16.7 kWh
#   O2 liquefaction  "< 2 kW" for the same system's ~0.96 kg/h of O2 (same
#                    source, slide 4): at most 2.1 kWh/kg O2    at most 1.79 kWh
#
# The low end's electrolysis is a target-based figure (DOE HFTO system status,
# Johnson's concept at best case).  Kornuta et al. 2019, a plant-level bound on
# this column, sits below it, from Moran's 1991 subsystem study (NASA-TM-103730):
# 4.41 kWh/kg of water for electrolysis (Table II, printed p. 16), and for the
# Mars-scaled plant 2,790 kW at 378.2 kg/h of water (printed pp. 6 and 17),
# about 7.4 kWh/kg all in.  The "~7.1 with the cryocooler, 2 MW at 280 kg/hr"
# once quoted here is not in that report (General_Research rc-836).
# The band is 15.2 to 26.3 kWh/kg; the row carries the LOW end, by owner
# decision: the least energy the sources support, which is the convention for
# a term that removes a free lunch rather than one that sets a level.  The
# cross-check is a whole plant: Kleinhenz & Paz, "A Lunar Water ISRU System
# Study for Human-Scale Propellant Production", PTMSS/SRR 2021 (NTRS
# 20210016820), electrolyse 15 t of water and liquefy the products for an
# MR 6 vehicle in 225 days on 46 kW, which is 21.3 kWh per kg of propellant.
_ISRU_PROCESSING_WH_PER_KG = {
    "hydrolox  (LH2 / LOX)":                 15_200.0,  # see above
    "Water  (electrothermal / resistojet)":  0.0,       # burns liquid water as stored
    "Water  (gridded ion / ECR)":            0.0,       # ionises water vapour as stored
    "Solar thermal steam  (water)":          0.0,       # boils water as stored
    "Mass driver  (regolith reaction mass)": 0.0,       # throws rock as dug
    "Metal / water  (ALICE, Al + H2O)":      float("nan"),  # the metal half has no refining source; gated out
}


def _apply_isru_processing(df: pd.DataFrame) -> None:
    """Attach `isru_processing_wh_per_kg`, in place.

    Rows with no ISRU feed get NaN: nothing makes them, so there is nothing to
    charge.  A row WITH a feed and no `_ISRU_PROCESSING_WH_PER_KG` entry raises
    rather than defaulting, because zero is a claim (the feed is used as it
    comes) and has to be made on purpose.
    """
    out = []
    for _, row in df.iterrows():
        name = str(row["name"])
        feed = row.get("isru_feed_kg_per_kg")
        if feed is None or pd.isna(feed):
            if name in _ISRU_PROCESSING_WH_PER_KG:
                raise KeyError(f"{name!r} has an ISRU processing energy but no ISRU feed")
            out.append(float("nan"))
            continue
        if name not in _ISRU_PROCESSING_WH_PER_KG:
            raise KeyError(
                f"ISRU propellant {name!r} has no _ISRU_PROCESSING_WH_PER_KG "
                f"entry: state what turning its feed into propellant costs, "
                f"0.0 if it is used as it comes"
            )
        out.append(float(_ISRU_PROCESSING_WH_PER_KG[name]))
    df["isru_processing_wh_per_kg"] = out


# Every multiplier below is an engineering SCENARIO: each is anchored on one
# article or one density conversion, named in its comment, with no source
# record or mass/volume boundary of its own (General_Research rc-586).
_STORAGE_CLASS_TANK_MULT = {
    # class            × base   anchor
    "storable_liquid":   1.00,  # 0.025 kg/L → NTO at 1.45 kg/L is 1.7% of propellant mass
    "benign_liquid":     0.90,  # water; no cryo insulation, no toxicity handling
    "mild_cryogen":      1.15,  # LOX at 1.141 kg/L → 2.5%; MLI but no vapour-cooled shield
    "deep_cryogen":      1.50,  # LH2; hydrolox blend lands at 10.4% vs Centaur's ~9.7% measured
    "sublimating_solid": 0.45,  # iodine at 4.93 kg/L → 0.23%; a heated reservoir, not a tank
    "solid_motor":       5.00,  # APCP at 1.80 kg/L → 6.9%; Star 48B burnout/propellant is 6.4%
    "propellantless":    0.00,
}


def _tank_kg_per_L(storage_class: str, pressure_mpa: float = 0.3) -> float:
    """kg of tankage per litre of propellant stored, by storage class.

    `pressure_mpa` is read only for `supercritical_gas`, where the tank is a
    COPV and its mass is set by storage pressure rather than by insulation.
    Everything else takes a flight-anchored multiple of _TANK_BASE_KG_PER_L.
    """
    if storage_class == "supercritical_gas":
        # 1.5·p/(PV/W) is kg per CUBIC METRE (Pa / (J/kg) = kg/m³); this table
        # quotes tankage per LITRE, so divide by 1,000.
        return 1.5 * (float(pressure_mpa) * 1e6) / _COPV_PERFORMANCE_J_PER_KG / 1_000.0
    try:
        return _TANK_BASE_KG_PER_L * _STORAGE_CLASS_TANK_MULT[storage_class]
    except KeyError:
        raise KeyError(
            f"unknown storage_class {storage_class!r}: add it to "
            f"_STORAGE_CLASS_TANK_MULT with an anchor, do not default it"
        ) from None


# Helper: combined Isp / density / cost for a fuel + oxidiser pair, weighted
# by the stage mixture ratio (oxidiser-to-fuel by mass).
def _blend(of_ratio: float, fuel: dict, ox: dict) -> dict:
    """
    Blend fuel + oxidiser into a combined-propellant dict.
    of_ratio = mass(oxidiser) / mass(fuel) at stoichiometric / stage design.
    """
    fuel_frac = 1.0 / (1.0 + of_ratio)
    ox_frac   = of_ratio / (1.0 + of_ratio)
    # combined density (mass-weighted reciprocal, volumes add)
    rho = 1.0 / (fuel_frac / fuel["density_kg_per_L"]
                 + ox_frac  / ox["density_kg_per_L"])
    cost_kg = fuel_frac * fuel["cost_usd_per_kg"] + ox_frac * ox["cost_usd_per_kg"]
    # Combined tankage.  Fuel and oxidiser sit in SEPARATE tanks at different
    # temperatures, so the two contributions are summed over their own volumes
    # rather than averaged, which is the whole reason hydrolox is punished and
    # methalox is not: LOX and LCH4 share a thermal class, LOX and LH2 do not.
    v_fuel = fuel_frac / fuel["density_kg_per_L"]
    v_ox   = ox_frac   / ox["density_kg_per_L"]
    tank_per_kg = (
        v_fuel * _tank_kg_per_L(fuel["storage_class"], fuel.get("pressure_mpa", 0.3))
        + v_ox * _tank_kg_per_L(ox["storage_class"],   ox.get("pressure_mpa", 0.3))
    )
    return {
        "density_kg_per_L":   rho,
        "ref_cost_usd_per_kg": cost_kg,
        "fuel_mass_fraction":  fuel_frac,
        "ox_mass_fraction":    ox_frac,
        "tank_kg_per_L":       tank_per_kg * rho,
    }


# Reference component prices ($/kg); these are intermediate, used only to
# build the combined propellant rows below.  Values verified May 2026
# against the cited authoritative sources.
#
#   RP-1       Haltermann Solutions / SpaceInsider, typical $2-3/kg in bulk.
#              Comparator: DLA's FY2026 standard, $10.62/US gal (~$3.46/kg at
#              0.810 kg/L), a DoD price with DLA overhead; RP-1 keeps the
#              commercial figure, as hydrazine does (General_Research rc-312).
#   LH2        NASA contract pricing 2024-25, ~$6/kg base + handling overhead
#   LCH4       ~$400/tonne, a liquefied-product midpoint of the World Bank Pink
#              Sheet's 2025 means: hub-gas content ~$0.19/kg, delivered liquid
#              (Japan LNG) ~$0.63/kg.  2025 dollars.
#   LOX        DLA Energy Aerospace Standard Prices FY2026 (effective Oct 1
#              2025), attachment p. 2: propellant oxygen $296.77 per short ton
#              = $0.327/kg (NSNs 9135009652527 / 9135016653259); the second
#              NSN pair prints $319.64 = $0.352/kg.  Oct-2025 dollars.  Until
#              data contract 1.30.0, FY2025's $335.89 for the same NSNs,
#              $0.37/kg (General_Research rc-311).
#   N2O4       DLA Energy Aerospace Standard Prices FY2026 (effective Oct 1
#              2025), attachment p. 2: N2O4 MON-3 $95.53/lb = $210.61/kg.
#   MMH        the same schedule: MMH $219.10/lb = $483.03/kg.  Both DoD
#              standard prices, which include DLA's procurement overhead.
#              Until data contract 1.30.0 they were a DOD FY20 list's $35 and
#              $100/kg, a list that can no longer be found (General_Research
#              rc-326).  Every NTO blend moves with them.
#   Hydrazine  commercial ~$75.8/kg: Space Insider, "How Much Does Rocket Fuel
#              Really Cost?" (J. Seibert, Jun 13 2023), not an AIAA paper.  The
#              $30.5/kg once quoted beside it as a DOD FY20 standard price is,
#              in that article, the Defense Working Capital Fund price of LH2,
#              not hydrazine.  The FY20 list can no longer be found.  DLA's
#              hydrazine standard is quoted in its row's notes as the
#              government price and not used.
#   Xenon      INL/RPT-23-75203, ~$60/L in Q1 2023 = $10,243/kg at STP; the
#              $10,000/kg kept here is Q1-2023 dollars, 2.4% under it.
#              Density: NSTAR/Dawn supercritical storage ~2.0 g/cm³
#              (NBP liquid Xe = 3.057 g/cm³ is unreachable in flight tanks).
#   Argon      SETS Space 2024, bulk industrial ~$7-15/kg.
#              Density: NBP liquid 1.395 g/cm³ (high-pressure gas ~0.5 g/cm³).
#
# v1.9.0 added `storage_class` to every component (and `pressure_mpa` to the
# supercritical ones) so tankage mass can be derived rather than guessed, plus
# the components needed by the propellants the table had been missing:
#
#   UDMH       Wikipedia / Astronautix, Proton and Long March heritage.
#              ~$80/kg; Chinese and Russian production, no Western market.
#   Aerozine-50 50/50 UDMH-hydrazine by mass, Titan / Apollo SPS.
#   HTP-98     98% hydrogen peroxide.  $65/kg since data contract 1.30.0:
#              Epic Aerospace's listed price for 98% HTP (Capabilities page),
#              minimum order 280 kg, shipping of $3,500-8,500 extra and not in
#              the figure (General_Research rc-319).  Before that, bulk ~$5/kg,
#              UNSOURCED since 1.17.1: it
#              was cited to "Evonik / Peroxide Propulsion propellant-grade
#              quotes 2024" on peroxidepropulsion.com, which no longer carries
#              them (the domain now serves unrelated content), and no
#              institutional HTP price has been found to replace it.  The value
#              stands pending re-sourcing.  Cheapest storable oxidiser there is.
#   GN2        Cold gas.  Nitrogen is nearly free; the COPV is the whole cost.
#              Stored at 30 MPa, ρ ≈ 0.25 kg/L.
#   Krypton    A BAND since data contract 1.22.0 (rc-059), and the price is its
#              geometric centre, $794/kg.  The low end is bulk: INL/RPT-23-75203
#              (2023), Sec. 1, found Kr prices "hover around $1/L", ~$267/kg
#              at 3.75 g/L, taken as $300.  The high end is the bottom of SETS
#              Space's 2024
#              flight-grade quote, "$2,100-$4,800".  The two measure different
#              markets (an air-separation by-product, and a propellant-grade
#              cylinder), which is why the row is a band and not either of
#              them; it was an unsourced $300 until 1.22.0.  ~13x cheaper than
#              Xe and about 10× more abundant in air.  Stored supercritical at
#              ~18 MPa, ρ ≈ 0.55 kg/L; much worse than Xe, which is why the
#              tank term matters here.
#   Iodine     ~$73/kg, the 2025 crystal spot average (USGS Mineral
#              Commodity Summaries 2026, Iodine, p. 2); SQM's average sales
#              price was $73.4/kg in Q2 2026.  A market price, not a
#              propellant-grade quote.  An unsourced ~$60 until data contract
#              1.30.0 (General_Research rc-292).  ρ 4.93 kg/L as a SOLID at ambient
#              pressure: the densest storable electric propellant known.
#   Water      Spaceflight-grade deionised, ~$2/kg delivered.  The only entry
#              in this table an asteroid can supply.
#   ASCENT     AF-M315E hydroxylammonium-nitrate monoprop.  ~$500/kg reflects
#              pilot-scale production, not chemistry; GPIM flew ~1 kg of it.
#   APCP       Ammonium-perchlorate composite, HTPB binder + Al.  ~$15/kg for
#              the grain; the case and nozzle dominate the article cost.
#   PTFE       Teflon bar stock for pulsed-plasma thrusters, ~$25/kg.
#   EMI-BF4    Ionic liquid for electrospray, ~$2,000/kg at research volume.
#   Indium     FEEP propellant, ~$250/kg; ρ 7.31 kg/L liquid.
#   Mercury    Historic ion propellant (SERT-II; ATS-6 flew cesium).  ~$60/kg, ρ 13.53,
#              still the best storage density ever flown, and banned under the
#              2013 Minamata Convention.  Present so the record is complete.
#   Lithium    MPD-thruster propellant, ~$80/kg, heated liquid reservoir.
#   Ammonia    Arcjet / resistojet working fluid, ~$1.50/kg bulk.
#   LF2        Liquid fluorine, ~$20/kg.  Highest-performing practical oxidiser
#              and completely unflyable; see the Li/F2/H2 row.
#   Al-powder  Aluminium fuel for ALICE-class metal/water propellants, ~$3/kg.
#   CO         Carbon monoxide, liquid at 81 K.  Makeable from carbonaceous
#              regolith; pairs with LOX for a fully-ISRU chemical stage.
# Krypton's price band (rc-059, data contract 1.22.0); see the component notes
# above.  Bulk (INL/RPT-23-75203, ~$1/L) to the bottom of SETS Space's 2024
# flight-grade quote.  The component carries the band's geometric centre.
KRYPTON_USD_PER_KG_LOW  =   300.0
KRYPTON_USD_PER_KG_HIGH = 2_100.0

# Where the component DENSITIES come from, and at what condition (General_
# Research rc-673, rc-675 to rc-678, rc-808).  Each row built on a component
# names it in its notes.
#   RP-1, N2O4, MMH, Hydrazine, UDMH   DoD Manual 4145.26, Appendix 2, Table
#              AP2.T18, p. 214, all at 20.0 C: RP-1 0.81, N2O4 1.45, MMH
#              0.87, hydrazine 1.01, UDMH 0.79 kg/L.  UDMH's 0.793 carries a
#              third decimal the table does not give; it is kept, unsourced
#              at that digit.
#   LCH4       pure methane at its normal boiling point, 111.6 K: 422.5 kg/m3
#              (IMO Resolution MSC.420(97), Annex 18, Table 3), stored as
#              0.422.  Not an LNG mixture.
#   HTP-98     98% H2O2 at 25 C and 1 atm, 1430.9 kg/m3 (NASA NTRS
#              20030020732, Appendix A, sec. 6.2, Table 6.1, p. 165, which
#              reproduces FMC Chemicals' Technical Bulletin 67), rounded.
#   Aerozine50 the top of NASA TM-X-53859's specific-gravity range, 0.894 to
#              0.903 (Table 1, p. 8).  The same table's liquid density, 56.1
#              lb/ft3 at 77 F, is 0.8986 kg/L, 0.5% lower; 0.903 is kept.
#   LH2        hydrogen at its 20.3 K normal boiling point, 70.8 kg/m3 (IMO
#              MSC.420(97), Annex 18, Table 3).
#   LOX, ArgonLIQ  at sea-level pressure, 101.325 kPa: oxygen 1141 g/L at
#              90.2 K and argon 1395 g/L at 87.3 K (NIST S 7101.52 Ver. 3,
#              Appendix B, Table 1, p. 17).  Each row built on LH2 or LOX
#              takes these normal-boiling-point densities; no row models a
#              subcooled or pressurised state (General_Research rc-674).
#   Iodine     solid iodine at 25 C, 4.93 g/cm3 (WHO/HEP/ECH/WSH/2020.5,
#              Table 1.1, p. 2): the material's density, not a loose-packed
#              reservoir's.
_COMPONENTS = {
    "RP-1":      {"density_kg_per_L": 0.810, "cost_usd_per_kg":      2.50, "storage_class": "storable_liquid"},
    "LH2":       {"density_kg_per_L": 0.0708,"cost_usd_per_kg":     10.00, "storage_class": "deep_cryogen"},   # base + handling
    "LCH4":      {"density_kg_per_L": 0.422, "cost_usd_per_kg":      0.40, "storage_class": "mild_cryogen"},   # ~$400/tonne, see above
    "LOX":       {"density_kg_per_L": 1.141, "cost_usd_per_kg":     0.327, "storage_class": "mild_cryogen"},
    "N2O4":      {"density_kg_per_L": 1.450, "cost_usd_per_kg":    210.61, "storage_class": "storable_liquid"},   # DLA FY2026 MON-3
    "MMH":       {"density_kg_per_L": 0.870, "cost_usd_per_kg":    483.03, "storage_class": "storable_liquid"},   # DLA FY2026
    "Hydrazine": {"density_kg_per_L": 1.010, "cost_usd_per_kg":     75.00, "storage_class": "storable_liquid"},  # DOD ref + handling
    "Xenon":     {"density_kg_per_L": 1.868, "cost_usd_per_kg": 10_000.00, "storage_class": "supercritical_gas", "pressure_mpa": 10.0},
    # v1.10.0.  Argon used to be ONE component carrying liquid-argon density
    # (1.395 kg/L, normal boiling point 87.3 K) with the storage class of a
    # cryogen and a boil-off of zero; the row's own two comments said "liquid
    # NBP (cryogenic storage)" and "stored supercritical at ambient
    # temperature" three lines apart.  You cannot have both: 1.395 kg/L only
    # exists at 87 K, and at 87 K it boils.  The combination handed argon the
    # lightest tank of any gas in the table AND exemption from the hold-time
    # penalty every other cryogen pays, which is a free resource rather than a
    # propellant.  Split into the two real articles instead, and let Module 4's
    # per-asteroid search decide which one a mission flies.
    #
    #   ArgonSC   what has actually flown.  Every noble-gas EP system ever
    #             launched: xenon on Dawn/BepiColombo/SMART-1, krypton on
    #             Starlink v1, argon on Starlink V2, stores its propellant
    #             supercritical in a COPV at ambient temperature.  Density is
    #             derived below, not asserted.
    #   ArgonLIQ  the large-stage architecture: liquid at 87.3 K under MLI,
    #             which is how you would really feed a multi-tonne NEP stage.
    #             Studied, never flown, so the propellant row built on it is
    #             tagged `development` and the default search excludes it.
    #
    # BOTTLED-GAS DENSITIES ARE THE REFERENCE EQUATIONS OF STATE AT 293.15 K
# (data contract 1.28.0; owner's decision, General_Research rc-816, rc-857,
# rc-858, rc-859).  Each bottle is at room temperature and its stated pressure,
# read from CoolProp 8.0.0:
#   ArgonSC  0.3135 kg/L at 18 MPa, Tegeler, Span & Wagner (J. Phys. Chem.
#            Ref. Data 28, 779, 1999).  Was 0.300, a round figure between a
#            Peng-Robinson 0.321 and a compressibility-chart 0.298.
#   Krypton  0.872 kg/L at 18 MPa, Lemmon & Span (2006).  Was 0.550, which
#            that equation gives only near 370 K.
#   GN2      0.302 kg/L at 30 MPa, Span et al. (2000).  Was 0.250 (~350 K).
#   Xenon    1.868 kg/L at 10 MPa, Lemmon & Span (2006).  Was 2.000 (~284 K).
#            Near xenon's 289.7 K critical point its density is steep in
#            temperature, so a bottle held colder or warmer than 293 K holds
#            measurably more or less; the row assumes room temperature.
# The COPV mass per litre does not depend on the gas, so the tank fractions
# move inversely: argon 22.0% (was 22.9%), krypton 7.9% (12.5%), nitrogen
# 38.0% (45.9%), xenon 2.05% (1.91%).  Since data contract 1.32.0 xenon's two
# rows carry the 5.1% Dawn flew instead (`_XENON_TANK_KG_PER_KG`).
    #
    # Note the result barely moves with pressure, and that is the physics
    # rather than a coincidence: COPV mass goes as 1.5·p/(PV/W) and stored
    # density goes as p·M/(ZRT), so the tank FRACTION is ~1.5·Z·R·T/(M·(PV/W)),
    # pressure cancels and molar mass is what is left, times Z.  Z is not one
    # here: at these bottles it is 0.94 for argon, 0.71 for krypton and 0.29
    # for xenon (pM / rho R T), so the heavy gases bottle better still than M
    # alone predicts.  By that relation xenon 2.05% /
    # krypton 7.9% / argon 22.0% still reads M = 131.3 / 83.8 / 39.9
    # backwards, and it is the whole reason a cheap propellant is not
    # automatically a good one.
    "ArgonSC":   {"density_kg_per_L": 0.3135, "cost_usd_per_kg":     10.00, "storage_class": "supercritical_gas", "pressure_mpa": 18.0},
    "ArgonLIQ":  {"density_kg_per_L": 1.395, "cost_usd_per_kg":     10.00, "storage_class": "mild_cryogen"},     # liquid at NBP 87.3 K

    # ── v1.9.0 additions ─────────────────────────────────────────────────────
    "UDMH":      {"density_kg_per_L": 0.793, "cost_usd_per_kg":     80.00, "storage_class": "storable_liquid"},
    "Aerozine50":{"density_kg_per_L": 0.903, "cost_usd_per_kg":     90.00, "storage_class": "storable_liquid"},
    "HTP-98":    {"density_kg_per_L": 1.431, "cost_usd_per_kg":     65.00, "storage_class": "storable_liquid"},
    "GN2":       {"density_kg_per_L": 0.302, "cost_usd_per_kg":      1.00, "storage_class": "supercritical_gas", "pressure_mpa": 30.0},
    "Krypton":   {"density_kg_per_L": 0.872, "cost_usd_per_kg": float(band_centre(KRYPTON_USD_PER_KG_LOW, KRYPTON_USD_PER_KG_HIGH)), "storage_class": "supercritical_gas", "pressure_mpa": 18.0},
    "Iodine":    {"density_kg_per_L": 4.930, "cost_usd_per_kg":     73.00, "storage_class": "sublimating_solid"},
    "Water":     {"density_kg_per_L": 1.000, "cost_usd_per_kg":      2.00, "storage_class": "benign_liquid"},  # $2/kg a scenario (rc-577)
    "ASCENT":    {"density_kg_per_L": 1.470, "cost_usd_per_kg":    500.00, "storage_class": "storable_liquid"},
    "APCP":      {"density_kg_per_L": 1.800, "cost_usd_per_kg":     15.00, "storage_class": "solid_motor"},
    "PTFE":      {"density_kg_per_L": 2.200, "cost_usd_per_kg":     25.00, "storage_class": "sublimating_solid"},
    "EMI-BF4":   {"density_kg_per_L": 1.240, "cost_usd_per_kg":  2_000.00, "storage_class": "storable_liquid"},
    "Indium":    {"density_kg_per_L": 7.310, "cost_usd_per_kg":    250.00, "storage_class": "sublimating_solid"},
    "Mercury":   {"density_kg_per_L":13.530, "cost_usd_per_kg":     60.00, "storage_class": "storable_liquid"},
    "Lithium":   {"density_kg_per_L": 0.534, "cost_usd_per_kg":     80.00, "storage_class": "storable_liquid"},
    "Ammonia":   {"density_kg_per_L": 0.682, "cost_usd_per_kg":      1.50, "storage_class": "storable_liquid"},
    "LF2":       {"density_kg_per_L": 1.505, "cost_usd_per_kg":     20.00, "storage_class": "mild_cryogen"},
    "Al-powder": {"density_kg_per_L": 2.700, "cost_usd_per_kg":      3.00, "storage_class": "solid_motor"},
    "CO":        {"density_kg_per_L": 0.789, "cost_usd_per_kg":      1.00, "storage_class": "mild_cryogen"},
}

# ─── MIXTURE RATIOS  (v1.15.0) ───────────────────────────────────────────────
# Oxidiser-to-fuel by mass, per blend.  Named rather than written inline
# because TWO modules weight a price by them: `_blend` below, and the live
# commodity path in prices.py, which reconstructs the fuel mass fraction as
# 1/(1+O/F) so that a live kerosene quote moves only the kerosene half of
# kerolox.
#
# ⚠️  Those were two copies of 2.30 and 3.60 in two files until v1.15.0, and a
# duplicated constant is a constant that gets retuned in one place.  Retuning
# the blend alone would have left the live path pricing the OLD mixture, and
# nothing would have said so: both numbers are plausible, the difference is a
# few percent of a propellant cost, and only the `--live` build would carry it.
# Anything that needs a mixture ratio reads it from here.
_OF_RATIOS = {
    "kerolox":    2.30,
    "hydrolox":   6.00,
    "methalox":   3.60,
    "mmh_nto":    1.65,
    "udmh_nto":   2.60,
    "a50_nto":    2.00,
    "htp_rp1":    7.00,
    "co_lox":     0.57,
    "al_water":   1.00,
}


def fuel_mass_fraction(blend: str) -> float:
    """The FUEL share of one kilogram of `blend`, by mass.

    `_OF_RATIOS` is oxidiser-to-fuel, so the fuel is 1/(1+O/F) of the mixture.
    This is the weight prices.py applies to a live fuel quote before folding
    the reference oxidiser price back in; it is a function rather than a second
    table so there is one mixture ratio per blend and not two.
    """
    return 1.0 / (1.0 + _OF_RATIOS[blend])


_kerolox    = _blend(_OF_RATIOS["kerolox"],  _COMPONENTS["RP-1"],      _COMPONENTS["LOX"])
_hydrolox   = _blend(_OF_RATIOS["hydrolox"], _COMPONENTS["LH2"],       _COMPONENTS["LOX"])
_methalox   = _blend(_OF_RATIOS["methalox"], _COMPONENTS["LCH4"],      _COMPONENTS["LOX"])
_mmh_nto    = _blend(_OF_RATIOS["mmh_nto"],  _COMPONENTS["MMH"],       _COMPONENTS["N2O4"])
_udmh_nto   = _blend(_OF_RATIOS["udmh_nto"], _COMPONENTS["UDMH"],      _COMPONENTS["N2O4"])
_a50_nto    = _blend(_OF_RATIOS["a50_nto"],  _COMPONENTS["Aerozine50"],_COMPONENTS["N2O4"])
_htp_rp1    = _blend(_OF_RATIOS["htp_rp1"],  _COMPONENTS["RP-1"],      _COMPONENTS["HTP-98"])
_co_lox     = _blend(_OF_RATIOS["co_lox"],   _COMPONENTS["CO"],        _COMPONENTS["LOX"])
_al_water   = _blend(_OF_RATIOS["al_water"], _COMPONENTS["Al-powder"], _COMPONENTS["Water"])
# Li/F2/H2 tripropellant: Rocketdyne's 1960s test-stand mixture.  Blended in
# two steps because _blend takes a pair, lithium against fluorine first, then
# the hydrogen folded in as the "fuel" against that pair as the "oxidiser".
# 2Li + F2 → 2LiF is stoichiometric at F2/Li = 2.73; the engine ran fuel-rich
# at roughly 2.0, with hydrogen at ~8% of total mass as a low-molecular-weight
# working fluid.  Approximate; the row is gated out and the exact split moves
# Isp by a few seconds, not by a category.
_li_f2      = _blend(2.00, _COMPONENTS["Lithium"],   _COMPONENTS["LF2"])
_lifh       = _blend(11.3, _COMPONENTS["LH2"],
                     {"density_kg_per_L": _li_f2["density_kg_per_L"],
                      "cost_usd_per_kg":  _li_f2["ref_cost_usd_per_kg"],
                      "storage_class":    "mild_cryogen"})

# ─── MATURITY GATE  (v1.9.0) ─────────────────────────────────────────────────
# `status` on a propellant means exactly what it means on a launch vehicle, and
# Module 4 filters on it the same way (`operational_propellants_only`):
#
#   operational   Has flown and moved a real spacecraft.  In the default search.
#   development   Hardware exists and has been fired, but not in flight.
#   concept       Designed on paper, or demonstrated only as physics.
#   retired       Flew, and will not fly again, kept so the record is complete
#                 and so nobody re-derives it as a bright idea.
#
# Two flags matter as much as the status, because they disqualify a propellant
# from THIS mission profile regardless of how mature it is:
#
#   restartable   A return mission fires its second burn years after launch.
#                 A solid motor cannot do that, so APCP is in the table and
#                 permanently out of the search.  Documented, not silent.
#   propellantless Sails and tethers have no mass ratio, so the rocket equation
#                 says a sail can move any payload for free.  It cannot; its
#                 characteristic acceleration is ~0.1 mm/s², which is fine for a
#                 6 kg cubesat and meaningless for a hold full of ore.  Flagged
#                 so Module 4 excludes them rather than reporting infinite
#                 payload.  Sizing a sail properly needs a thrust-limited
#                 trajectory model this pipeline does not have.
#
# `isru_feed_kg_per_kg` / `isru_feed_material` generalise what used to be a
# hardcoded hydrolox-only check.  A propellant an asteroid can supply is worth
# far more than its Isp suggests, and water is not the only route: a steam
# rocket burns the water directly at 1.0 kg feed per kg propellant against
# hydrolox's 1.286, and a mass driver throws raw regolith.

PROPELLANTS_REFERENCE: List[dict] = [
    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL, chemical
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                  "kerolox  (RP-1 / LOX)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1957,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _kerolox["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.015,   # RP-1 is storable; the LOX half boils.  Weighted by the 1:2.30 mix ratio.
        "isp_vac_s":             340,
        "exhaust_vel_m_per_s":   340 * G0_M_S2,
        "density_kg_per_L":      _kerolox["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _kerolox["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _kerolox["ref_cost_usd_per_kg"] * _kerolox["density_kg_per_L"],
        "yfinance_proxy":        "heating_oil",   # RP-1 ≈ refined kerosene
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Workhorse 1st-stage propellant (Falcon 9, Atlas V kerolox).  "
                 "Vac Isp 340 s is 0.9% above a measured engine, Energomash's "
                 "RD-191 at 337 s (Kim, Jung & Kim, J. Korean Soc. Propulsion "
                 "Eng. 17(6), 2013, Table 5); the Saturn V first stage ran "
                 "304 s (Thapa, J. Materials Physics & Chemistry 11(1), 2023), "
                 "the family's low end.  Combined cost "
                 "weighted at 1:2.30 RP-1:LOX mix ratio.  RP-1's 0.810 kg/L is DoD Manual 4145.26's 0.81 at 20 C (Appendix 2, Table AP2.T18, p. 214); the density here is the mix of that and the LOX component (General_Research rc-675).",
    },
    {
        "name":                  "hydrolox  (LH2 / LOX)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1961,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "deep_cryogen",
        "tank_kg_per_L":         _hydrolox["tank_kg_per_L"],
        # Stoichiometric water demand for an ISRU hydrolox stage: electrolysis
        # yields 8 kg O2 per kg H2, and a 6:1 O/F stage burns 9/(1+6) kg of
        # water per kg of propellant.  This is the number Module 4 used to
        # carry as a hardcoded constant for the only ISRU propellant it knew.
        "isru_feed_kg_per_kg":   9.0 / 7.0,
        "isru_feed_material":    "water",
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.05,   # The worst case by far.  LH2 boils at 20 K and has the lowest heat of vaporisation of any propellant; even with multi-layer insulation and an active cryocooler, long-duration storage runs 0.03-0.1%/day, a scenario band with no single source (General_Research rc-490).  This is why no flown mission has ever performed a deep-space arrival burn on hydrolox after a multi-year cruise -- Centaur is rated for hours of loiter, not years.
        "isp_vac_s":             452,
        "exhaust_vel_m_per_s":   452 * G0_M_S2,
        "density_kg_per_L":      _hydrolox["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _hydrolox["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _hydrolox["ref_cost_usd_per_kg"] * _hydrolox["density_kg_per_L"],
        "yfinance_proxy":        None,            # LH2 has no spot ticker
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Highest chemical Isp.  Vac Isp 452 s is the RS-25's, at area "
                 "ratio 69:1 and O/F 6.0 (Jue, Space Shuttle Main Engine - "
                 "Thirty Years of Innovation, NTRS 20020046693).  Centaur's "
                 "RL10A-3-3A measured 444.4 +/- 2.5 s at O/F 5.0, 1.7% lower "
                 "(Baumeister, NASA/TM-2015-218736). "
                 "LH2 base price $3-6/kg (NASA contracts); bulk-handling overhead "
                 "lifts effective cost to ~$10/kg.  Used on SLS, Centaur.  Boil-off 0.05%/day and its 0.03-0.1%/day band are a scenario for a large, insulated, cryocooled tank, with no single source.  Modelled comparators: under 0.05%/day for a passive, shielded, ten-layer-MLI LEO depot (Honour et al., NTRS 20110013691); 2.5-5.0%/month of LH2 under 60-layer MLI, varying with orbit and tank (Perrin & Casler, NTRS 20160012100, Table 11) (General_Research rc-490).  Component densities are normal-boiling-point figures: LH2 70.8 kg/m3 at 20.3 K (IMO MSC.420(97), Annex 18, Table 3) and LOX 1141 g/L at 90.2 K (NIST S 7101.52 Ver. 3, Appendix B, Table 1) (General_Research rc-674).  No contract is named behind the LH2 base and the handling overhead is not itemised, so the $10/kg component is a SCENARIO.  Comparators: Space Insider's ~$6.1/kg, a 2023 US defense moving average, and DLA's FY2025 standard of $10.69/lb (~$23.57/kg), a DoD price (General_Research rc-576).",
    },
    {
        "name":                  "methalox  (LCH4 / LOX)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          2022,   # Zhuque-2 Mission F1, its first launch; F2 reached orbit in 2023
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _methalox["tank_kg_per_L"],
        # Sabatier from asteroid water plus carbonaceous CO2 is possible in
        # principle, but it needs a carbon source AND hydrogen AND a reactor,
        # and this pipeline prices neither the reactor nor the carbon.  Left
        # unavailable rather than credited on a maybe.  Measured in
        # economicspace on 2026-10-16 (its CLAUDE.md, "Measured and
        # declined"): from CO2 ice it needs ~5.85 kg of comet-mix ice per kg
        # against hydrolox's 1.44 and won no mission on a cislunar sample; a
        # route from organics won only with electric propulsion excluded and
        # rests on an unsourced carbon-reduction step.
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.012,   # LCH4 boils at 112 K, close enough to LOX (90 K) that a single thermal system serves both -- the 'space-storable cryogen' argument for methalox.
        "isp_vac_s":             380,
        "exhaust_vel_m_per_s":   380 * G0_M_S2,
        "density_kg_per_L":      _methalox["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _methalox["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _methalox["ref_cost_usd_per_kg"] * _methalox["density_kg_per_L"],
        "yfinance_proxy":        "natural_gas",   # CH4 tracks NG=F (Henry Hub)
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Raptor (Starship) & BE-4 (Vulcan / New Glenn) engines.  "
                 "Comparator for the 380 s: DLR's RPA model of Raptor 2 RVAC "
                 "gives 368.5 s at O/F 3.4 and 365.9 s at this row's 3.6 "
                 "(Herberhold et al., CEAS Space J. 18, 2026, Table 2), on "
                 "assumed chamber and nozzle figures, since SpaceX publishes "
                 "none; a model, not a measurement, so 380 s stays "
                 "(General_Research rc-329).  "
                 "Vac Isp 380 s is SpaceX's Raptor upper-stage engine (2,940 kN) "
                 "as tabulated in Kim, Jung & Kim, J. Korean Soc. Propulsion "
                 "Eng. 17(6), 2013, Table 3, a 2013 development figure; "
                 "Energomash's RD-192 methane engine is 356 s in the same "
                 "paper.  LCH4 ~$400/tonne, 2025 dollars: a liquefied-product "
                 "midpoint of the World Bank Pink Sheet's hub gas (~$190/tonne) "
                 "and delivered LNG (~$630/tonne).  ISRU-makeable on Mars, as far as a Mars-analog bench test shows: CO2 captured from a simulated atmosphere and methanated with hydrogen from electrolysed regolith water, 31.7 g CH4/hr and 2.22 kg of CH4/O2 per 14-hour day (Muscatello et al., NASA NTRS 20130009664, abstract, p. 1).  Nothing has made it on Mars or in a flight system (General_Research rc-663).  Comparator: DLR models Raptor 2 RVAC at 368.5 s (O/F 3.4) and 365.9 s (O/F 3.6), calculated rather than measured, 3-4% below this 2013 figure (Herberhold et al. 2026, CEAS Space J. 18, Table 2; General_Research rc-329).  First flight is the first launch of a methalox vehicle, Zhuque-2 Mission F1 in 2022; Mission F2 in 2023 was the first LOX/LCH4 rocket to reach orbit (LandSpace, About Us, Milestones) (General_Research rc-760).  LCH4's 0.422 kg/L is pure methane at its 111.6 K normal boiling point, 422.5 kg/m3 (IMO Resolution MSC.420(97), Annex 18, Table 3), not an LNG mixture (General_Research rc-673).",
    },
    {
        "name":                  "MMH / NTO  (hypergolic)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1965,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _mmh_nto["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,   # Storable at room temperature indefinitely.  Voyager still had usable hydrazine after 45 years.
        "isp_vac_s":             321,
        "exhaust_vel_m_per_s":   321 * G0_M_S2,
        "density_kg_per_L":      _mmh_nto["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _mmh_nto["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _mmh_nto["ref_cost_usd_per_kg"] * _mmh_nto["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Storable hypergolic — standard for deep-space manoeuvring "
                 "(OMS, RCS, OSIRIS-REx propulsion).  Vac Isp 321 s, the best "
                 "hot-fire on record, a 490 N engine at area ratio 286:1; 309 s "
                 "at 44:1 (Schoenman 1992), and the Shuttle OMS ran 313 s (Thapa "
                 "2023).  Pricing is DLA's FY2026 Aerospace Standard Prices "
                 "(effective Oct 1 2025, attachment p. 2), MMH $219.10/lb "
                 "(~$483/kg) and NTO MON-3 $95.53/lb (~$211/kg), $313.41/kg at "
                 "this O/F: DoD standard prices including DLA overhead, not a "
                 "delivered commercial quote.  Until data contract 1.30.0 the "
                 "row used a DOD FY20 list's MMH $100/kg and NTO $35/kg, "
                 "$59.53/kg, a list that can no longer be found to re-check; "
                 "FY2025's schedule had MMH $225.40/lb and MON-3 $106.42/lb "
                 "(General_Research rc-326).  Component densities MMH 0.870 and N2O4 1.450 kg/L are DoD Manual 4145.26's 0.87 and 1.45 at 20 C (Appendix 2, Table AP2.T18, p. 214) (General_Research rc-676).",
    },
    {
        "name":                  "Hydrazine  (monoprop)",
        "type":                  "monopropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1960,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,   # Storable indefinitely.
        "isp_vac_s":             220,
        "exhaust_vel_m_per_s":   220 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Hydrazine"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Hydrazine"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Hydrazine"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Hydrazine"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Attitude control + small Δv.  Cat-bed decomposition.  "
                 "Vac Isp 220 s is the conservative end: a catalytic-bed "
                 "reactor measured 235 lbf-s/lbm (~97% of theoretical) at "
                 "50-55% ammonia dissociation and area ratio 44:1, and "
                 "230-235 s at 50:1 was 'realized easily' by 1968 (Price & "
                 "Evans, The Status of Monopropellant Hydrazine Technology, "
                 "JPL TR 32-1227, NTRS 19680006875).  "
                 "Pricing: commercial up to ~$75.8/kg (Space Insider, How Much "
                 "Does Rocket Fuel Really Cost?, J. Seibert, Jun 2023; until "
                 "0.12.4 cited as 'AIAA 2024').  Used $75/kg conservative for "
                 "aerospace.  The $30.5/kg once given here as hydrazine's DOD "
                 "FY20 standard price is, in that article, the Defense Working "
                 "Capital Fund price of LH2, and no document found attaches it "
                 "to hydrazine.  The "
                 "FY20 list can no longer be found to re-check; DLA's FY2025 "
                 "Aerospace Standard Price for HPH and H70 hydrazine is "
                 "$165.75/lb (~$365/kg), a DoD price including DLA overhead, "
                 "quoted as the government comparison and not used for the "
                 "value.  DLA's FY2026 HPH/H70 standard is $121.54/lb (~$267.95/kg), 26.7% below FY2025; still a DoD comparator beside the commercial $75 (General_Research rc-336).  Density 1.010 kg/L is DoD Manual 4145.26's 1.01 at 20 C (Appendix 2, Table AP2.T18, p. 214) (General_Research rc-676).",
    },
    {
        "name":                  "Xenon  (Hall / ion)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1998,   # Deep Space 1 / NSTAR
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _XENON_TANK_KG_PER_KG * _COMPONENTS["Xenon"]["density_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,   # Stored supercritical at ambient temperature; no boil-off.
        "isp_vac_s":             3_000,
        "exhaust_vel_m_per_s":   3_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Xenon"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Xenon"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Xenon"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Xenon"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "10× the Isp of chemical; low thrust ⇒ months of burn.  "
                 "Used by Dawn, BepiColombo, NEXT-C.  3,000 s is mid-envelope "
                 "for gridded ion: NEXT-C runs at Isp 1,400-4,160 s and "
                 "25-235 mN up to 6.85 kW (Monheiser et al., A Summary of the "
                 "NEXT-C Flight Thruster Proto-Flight Testing, NTRS "
                 "20210018563).  A Hall thruster runs lower: AEPS gives "
                 "~2,800 s at 12 kW (Shastry et al., IEPC-2024, NTRS "
                 "20240006249).  "
                 "INL/RPT-23-75203: Xe sold at around $60/L in Q1 2023 = "
                 "$10,243/kg at STP; used $10k/kg, Q1-2023 dollars.  Comparator: Epignosis Insights' composite fell to $2,650/kg by Aug 2026, analyst estimates rather than transactable prices, and NASA Glenn's Aug 2026 xenon buy publishes no quantity; $10,000 stays (General_Research rc-314).  The 54 kg/N is NEXT PM1's 12.7 kg (13.5 kg with harnesses) over 236 mN (NASA/TM-2011-216973, pp. 37-38), a predecessor proxy: NEXT-C is about 14 kg at 235 mN (NTRS 20205005689, pp. 4-5), ~60 kg/N, and neither figure states a system-mass boundary (General_Research rc-656).  Density 1.868 kg/L, the reference equation of state at 293.15 K / 10 MPa (Lemmon & Span 2006, CoolProp 8.0.0); until data contract 1.28.0 it was 2.000, which that equation gives only near 284 K, and the derived COPV was 0.0191 kg per kg of propellant, then 0.0205.  Since data contract 1.32.0 the tank is 0.051 kg per kg of xenon, as Dawn flew it: 21.6 kg around 425 kg (Valentian, US 8,893,514 B2, column 1, which gives communications satellites 10 to 13%).  Near xenon's 289.7 K critical point the density is steep in temperature, so the row assumes a room-temperature bottle (General_Research rc-688, rc-859).",
    },
    {
        "name":                  "Argon  (Hall / ion)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          2023,   # Starlink V2 mini
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _tank_kg_per_L("supercritical_gas", 18.0),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,   # Ambient-temperature COPV; nothing to boil.
        "isp_vac_s":             1_500,
        "exhaust_vel_m_per_s":   1_500 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["ArgonSC"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["ArgonSC"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["ArgonSC"]["cost_usd_per_kg"]
                                 * _COMPONENTS["ArgonSC"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Starlink-V2 thruster choice (SpaceX claims 2.4× thrust, 1.5× Isp "
                 "of their previous Kr design).  Bulk industrial $7-15/kg per "
                 "SETS Space 2024; used $10/kg midpoint.\n"
                 "v1.10.0: stored SUPERCRITICAL at 18 MPa and ambient "
                 "temperature, 0.3135 kg/L (reference equation of state at "
                 "293.15 K, Tegeler, Span & Wagner 1999, via CoolProp 8.0.0; "
                 "0.300 until data contract 1.28.0, General_Research rc-816), "
                 "which is what has flown — no spacecraft "
                 "has ever carried cryogenic argon.  Until v1.10.0 this row took "
                 "liquid-argon density (1.395 kg/L, 87.3 K) and a boil-off of "
                 "zero at the same time, which gave it the lightest tank of any "
                 "gas here and no cryogenic hold penalty.  Honestly stored it "
                 "pays 22.0% of its own mass in COPV against krypton's 7.9% and "
                 "xenon's 2.05% by the same relation (xenon's row carries "
                 "Dawn's flown 5.1%) — argon is the LIGHTEST noble gas, so it is the "
                 "worst of the three to bottle, and $10/kg does not buy that "
                 "back.  The cryogenic article is a separate row below.  Comparator: DLA's FY2026 technical argon, $1.14/lb (~$2.51/kg), a government standard of unreconciled purity and packaging, not a replacement (General_Research rc-310).  Its 1,500 s, 0.40 and 40 kg/N are generic mission-model SCENARIOS: SpaceX gives only relative figures (2.4x the thrust and 1.5x the Isp of the first generation, Progress Report 2023, p. 48), and NASA S3VI names argon with no values (General_Research rc-657).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL, chemical, added v1.9.0
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                  "UDMH / NTO  (hypergolic)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1965,   # Proton-K
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _udmh_nto["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             318,
        "exhaust_vel_m_per_s":   318 * G0_M_S2,
        "density_kg_per_L":      _udmh_nto["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _udmh_nto["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _udmh_nto["ref_cost_usd_per_kg"] * _udmh_nto["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Proton and Long March heritage; still the most-flown storable "
                 "bipropellant by tonnage.  Vac Isp 318 s at 2.6 O/F has no "
                 "measured UDMH/NTO engine behind it here.  It is bracketed by "
                 "a measured NTO/MMH engine, 309 s at area ratio 44:1 and 321 s "
                 "at 286:1 (Schoenman, AIAA-92-3800, NTRS 19920066503), and "
                 "sits below MMH as UDMH's higher molecular weight predicts.  "
                 "Slightly worse than MMH/NTO and considerably more "
                 "carcinogenic — present for completeness, not because it wins.  "
                 "Component densities: N2O4 1.450 kg/L is DoD Manual 4145.26's 1.45 at 20 C (Appendix 2, Table AP2.T18, p. 214); UDMH 0.793 kg/L sits on that table's 0.79, and its third decimal has no source (General_Research rc-676).",
    },
    {
        "name":                  "Aerozine-50 / NTO  (hypergolic)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1964,   # Titan II / Apollo SPS
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _a50_nto["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             314.5,
        "exhaust_vel_m_per_s":   314.5 * G0_M_S2,
        "density_kg_per_L":      _a50_nto["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _a50_nto["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _a50_nto["ref_cost_usd_per_kg"] * _a50_nto["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "50/50 UDMH-hydrazine by mass.  Apollo Service Propulsion System "
                 "and the Titan family; the engine that had to light after eight "
                 "days in cislunar space and always did.  Vac Isp 314.5 s, "
                 "AJ10-137 at area ratio 62.5:1 (Boyce); AEDC rated its injectors "
                 "at 311.4-312.8 s (Cuffe & Jacobs 1970).  Aerozine-50's 0.903 kg/L is the top of NASA TM-X-53859's specific-gravity range, 0.894-0.903 (Table 1, p. 8); the same table's 56.1 lb/ft3 at 77 F is 0.8986 kg/L, 0.5% lower (General_Research rc-678).  N2O4 1.450 kg/L is DoD Manual 4145.26's 1.45 at 20 C (Table AP2.T18, p. 214) (rc-676).",
    },
    {
        "name":                  "Green monoprop  (ASCENT / AF-M315E)",
        "type":                  "monopropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          2019,   # NASA GPIM
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             235,
        "exhaust_vel_m_per_s":   235 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["ASCENT"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["ASCENT"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["ASCENT"]["cost_usd_per_kg"]
                                 * _COMPONENTS["ASCENT"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Hydroxylammonium nitrate monoprop.  Flown on NASA's Green "
                 "Propellant Infusion Mission (2019); the Swedish LMP-103S "
                 "equivalent flew earlier on PRISMA (2010), whose HPGP system was a secondary mission objective (Mulkey & Cardiff, Green Propulsion: A NASA GSFC Assessment, NTRS 20240006111, pp. 10-11; General_Research rc-756).  That is LMP-103S's flight record, and none of its performance figures are used for this row.  Isp 235 s is the "
                 "GPIM GR-1 thruster's predicted vacuum Isp (Spores et al., "
                 "GPIM AF-M315E Propulsion System, AIAA JPC 2014, NTRS "
                 "20140012587, Table 1), a delivered figure like the hydrazine "
                 "row's 220 s.  The paper gives the propellants' theoretical "
                 "Isp as 257 s against hydrazine's 235 s (+12%) and density as "
                 "1.47 against 1.00 g/cc (+45%): ~50% more density-impulse, "
                 "and it is not acutely toxic, which is a "
                 "ground-handling saving this model does not price.  The $500/kg "
                 "is pilot-scale production, not chemistry.",
    },
    {
        "name":                  "HTP  (98% peroxide monoprop)",
        "type":                  "monopropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1951,   # de Havilland Super Sprite flight trials (first fired 1949)
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.002,   # slow catalytic self-decomposition, not boil-off; ~1%/yr in a passivated tank
        "isp_vac_s":             165,
        "exhaust_vel_m_per_s":   165 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["HTP-98"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["HTP-98"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["HTP-98"]["cost_usd_per_kg"]
                                 * _COMPONENTS["HTP-98"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Silver-screen decomposition.  Centaur RCS, Soyuz turbopump gas "
                 "generator, Black Arrow.  First flight 1951: the de Havilland Super Sprite, a catalytic hydrogen-peroxide engine first fired in 1949, began flight trials in 1951 (Science Museum Group, object 1962-104) (General_Research rc-762).  $65/kg, Epic Aerospace's listed price "
                 "for 98% HTP, minimum order 280 kg, with $3,500-8,500 shipping "
                 "on top and not included; the quote carries no effective date.  "
                 "Until data contract 1.30.0 it was an unsourced ~$5/kg, the "
                 "cheapest propellant in this table (General_Research rc-319).  "
                 "The lowest Isp of any liquid here.  165 s sits between the ~185 s "
                 "theoretical vacuum Isp of 98% H2O2 and the ~140 s older "
                 "empirical work observed at 80% efficiency (Hitt, Zakrzwski "
                 "& Thomas, Smart Materials and Structures 10(6), 2001, NTRS "
                 "20010102648).  The reason it "
                 "is here is the boil-off column: 0.002%/day is self-"
                 "decomposition, not evaporation, so unlike a cryogen the loss "
                 "does not accelerate with mission length.  Density 1.431 kg/L is 98% H2O2 at 25 C and 1 atm, 1430.9 kg/m3 (NASA NTRS 20030020732, Appendix A, Table 6.1, p. 165, reproducing FMC Chemicals' Technical Bulletin 67) (General_Research rc-677).",
    },
    {
        "name":                  "HTP / RP-1  (peroxide bipropellant)",
        "type":                  "bipropellant",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1969,   # Black Arrow R0, the first trial launch
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _htp_rp1["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.002,
        "isp_vac_s":             320,
        "exhaust_vel_m_per_s":   320 * G0_M_S2,
        "density_kg_per_L":      _htp_rp1["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _htp_rp1["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _htp_rp1["ref_cost_usd_per_kg"] * _htp_rp1["density_kg_per_L"],
        "yfinance_proxy":        "heating_oil",
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Black Arrow flew HTP/kerosene to orbit in 1971 — the only "
                 "British orbital launch.  First flight is its first launch, the R0 trial of 1969; R1 flew in 1970, and R3 put Prospero in orbit in October 1971 (UK Space Agency, About Black Arrow; Wight Aviation Museum, Black Arrow History) (General_Research rc-761).  Isp 320 s vac at 7:1 O/F, ρ 1.30 kg/L, "
                 "fully storable; priced on the HTP row's $65/kg, so no longer the "
                 "cheapest bipropellant here (it was, on an unsourced ~$5/kg, "
                 "until data contract 1.30.0).  The "
                 "combination that keeps getting rediscovered and keeps losing to "
                 "kerolox on Isp.  The density mixes two components at two reference temperatures: RP-1 0.810 kg/L, DoD Manual 4145.26's 0.81 at 20 C (Table AP2.T18, p. 214), and HTP-98 1.431 kg/L, 98% H2O2 at 25 C (NASA NTRS 20030020732, Table 6.1) (General_Research rc-675, rc-677).  Isp 320 s at 7:1 is a representative engineering value, not Black Arrow's.  Krishnan (AIAA Joint Propulsion Conference 2010, Table 3) gives the RD-161P H2O2 (~97%) / RP-1 development engine 3,128 N s/kg (~319 s) at O/F 5.9 and the flown Gamma-2 (~83% H2O2, O/F 8.23) 2,599 N s/kg (~265 s); his theoretical 98% frozen Isp is ~333 s (Table 2) (General_Research rc-525).",
    },
    {
        "name":                  "Cold gas  (GN2)",
        "type":                  "cold_gas",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1961,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _tank_kg_per_L("supercritical_gas", 30.0),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             70,
        "exhaust_vel_m_per_s":   70 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["GN2"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["GN2"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["GN2"]["cost_usd_per_kg"]
                                 * _COMPONENTS["GN2"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "The simplest thruster that exists and the worst.  Isp 70 s, and "
                 "at 30 MPa the COPV masses 46% of the nitrogen it holds — the "
                 "clearest demonstration in this table of why tankage belongs in "
                 "the rocket equation.  Present as the floor of the Isp range, "
                 "not as a candidate.  Comparator: DLA's FY2026 technical nitrogen, $0.16/lb (~$0.35/kg), of unstated grade, pressure and packaging against a high-pressure propellant row (General_Research rc-327).  Density 0.302 kg/L, the reference equation of state at 293.15 K / 30 MPa (Span et al. 2000, CoolProp 8.0.0); until data contract 1.28.0 it was 0.250, which that equation gives only near 350 K, and the COPV was 0.459 kg per kg of propellant where it is now 0.380 (General_Research rc-687, rc-858).",
    },
    {
        "name":                  "Solid  (APCP)",
        "type":                  "solid",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1958,
        "restartable":           False,   # ← disqualifying: see notes
        "propellantless":        False,
        "storage_class":         "solid_motor",
        "tank_kg_per_L":         _tank_kg_per_L("solid_motor"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             285,
        "exhaust_vel_m_per_s":   285 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["APCP"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["APCP"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["APCP"]["cost_usd_per_kg"]
                                 * _COMPONENTS["APCP"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Star 48B / Orion 38 class kick motor.  Vac Isp 286 s, ρ 1.80 "
                 "kg/L, storable for decades, and the case masses only 6.9% of "
                 "the grain (Star 48B burnout 129 kg on 2,010 kg loaded = 6.4%, "
                 "which is what the solid_motor multiplier is anchored to).\n"
                 "restartable=False, and that is disqualifying HERE: an asteroid "
                 "return fires its second burn years after the first, and a solid "
                 "cannot be relit or throttled.  It stays in the table because "
                 "'we did not consider solids' and 'solids cannot fly this "
                 "profile' are different statements and only one of them is true.",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL, electric, added v1.9.0
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                  "Krypton  (Hall)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          2019,   # Starlink v1.0
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _tank_kg_per_L("supercritical_gas", 18.0),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             2_000,
        "exhaust_vel_m_per_s":   2_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Krypton"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Krypton"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Krypton"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Krypton"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "SpaceX's first-generation Starlink satellites used krypton; "
                 "the second generation switched to argon (Starlink Progress "
                 "Report 2023, p. 48; General_Research rc-363).  The 2,000 s, "
                 "0.45 efficiency and 35 kg/N are generic mission-model "
                 "selections, not demonstrated krypton Hall performance: "
                 "NASA's small-spacecraft survey lists Kr Hall devices at "
                 "900-1,575 s and ~56-69 kg/N, with no efficiency (S3VI ch. 4, "
                 "Table 4-10, 2026, manufacturer data; rc-364).  ~13× cheaper than xenon at "
                 "$794/kg, the geometric centre of a band from $300/kg (bulk: "
                 "INL/RPT-23-75203, 2023, Sec. 1, 'hover around $1/L', ~$267/kg at "
                 "3.75 g/L) to $2,100/kg (the bottom of SETS Space's 2024 "
                 "flight-grade quote, $2,100-$4,800); it was an unsourced $300 "
                 "until data contract 1.22.0.  ~2/3 the Isp, and a materially "
                 "worse tank: 0.872 kg/L "
                 "supercritical against xenon's 1.868 means the COPV masses 7.9% "
                 "of the propellant against xenon's 2.05% by the same relation; "
                 "xenon's row carries Dawn's flown 5.1%, and no flown krypton "
                 "tank mass was found, so the two rows' tanks are not on one "
                 "basis and the comparison favours krypton.  Whether it beats "
                 "xenon is exactly the kind of trade this table now lets the "
                 "search resolve rather than assume.  The 0.45 is a total (thrust-power) efficiency and a scenario value.  NASA-457M's krypton discharge efficiency, 0.50 at 2,039 s and 300 V (Jacobson & Manzella, NASA/TM-2003-212700, App. p. 8), is a 50 kW-class lab figure on a narrower boundary: it brackets the value, it does not source it (General_Research rc-458).  Density 0.872 kg/L, the reference equation of state at 293.15 K / 18 MPa (Lemmon & Span 2006, CoolProp 8.0.0); until data contract 1.28.0 it was 0.550, which that equation gives only near 370 K, and the COPV was 0.125 kg per kg of propellant where it is now 0.079 (General_Research rc-686, rc-857).",
    },
    {
        "name":                  "Iodine  (Hall / gridded)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   8,
        "first_flight":          2020,   # ThrustMe NPT30-I2 on Beihangkongshi-1
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "sublimating_solid",
        "tank_kg_per_L":         _tank_kg_per_L("sublimating_solid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             2_000,
        "exhaust_vel_m_per_s":   2_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Iodine"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Iodine"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Iodine"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Iodine"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "First iodine electric propulsion in orbit: ThrustMe's NPT30-I2 "
                 "on Beihangkongshi-1, Nov 2020 (Rafalskyi et al., Nature 599, "
                 "2021).  Isp 2,000 s is a SCENARIO: NASA/TM-2015-218829 (p. 19) gives ~2,000 s as Busek's target for a full-scale iodine Hall system at high thrust, a target for that system and not a measured Hall or gridded figure (General_Research rc-807).  "
                 "Stored as a SOLID at ambient pressure, ρ 4.93 kg/L, solid iodine's density at 25 C (WHO/HEP/ECH/WSH/2020.5, Table 1.1, p. 2), the material and not a loose-packed reservoir (General_Research rc-808), so "
                 "the reservoir masses 0.23% of the propellant against xenon's "
                 "5.1% as flown on Dawn — by a wide margin the best storage density ever flown "
                 "outside mercury.  Cost $73/kg, the 2025 crystal spot average "
                 "(USGS Mineral Commodity Summaries 2026, Iodine, p. 2), beside "
                 "SQM's $71.7/kg 2025 average (Annual Report, p. 111) and "
                 "$73.4/kg in Q2 2026 (results presentation, slide 6): a market "
                 "price, not a propellant-grade quote.  Until data contract "
                 "1.30.0 it was an unsourced $60; the US$60 in Rafalskyi et al. "
                 "is a total propellant cost with no mass stated, not a price "
                 "per kg (General_Research rc-292).  The catch is condensable "
                 "exhaust plating out on cold surfaces, which is a "
                 "contamination problem this model does not price.",
    },
    {
        "name":                  "Water  (electrothermal / resistojet)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   8,
        "first_flight":          2019,   # JAXA AQT-D, deployed from Kibo 2019-11-20
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "benign_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("benign_liquid"),
        "isru_feed_kg_per_kg":   1.0,
        "isru_feed_material":    "water",
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             190,
        "exhaust_vel_m_per_s":   190 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Water"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Water"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Water"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Water"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Steam.  Resistively or microwave heated, Isp 150-234 s.  First "
                 "flight 2019: JAXA's AQT-D water-resistojet demonstration, deployed from Kibo on 20 Nov 2019 (JAXA).  Later: AQUARIUS on EQUULEUS, launched on Artemis I in Nov 2022; Pale Blue's resistojet on EYE, launched 3 Jan 2023 and first fired 3 Mar 2023; Momentus' microwave electrothermal thruster, whose first orbit raise was on Vigoride-5 on 8 May 2023.  RAISE-3, carrying Pale Blue's KIR, failed to reach orbit in 2022.  Tethers Unlimited's HYDROS-C (PTD-1, 2021) electrolyses water and burns the gases, so it is not this row's technology (General_Research rc-764).  The 190 s value is an estimate for higher-power "
                 "designs.  The band's top is a laboratory measurement: 234 s "
                 "from a NASA engineering-model vaporizer/resistojet at 6.86 "
                 "MJ/kg, 1,043 W (Morren 1992, NASA TM-105877, Table II), not a "
                 "flight figure; until data contract 1.26.0 the band stopped at "
                 "an unsourced 220 s (General_Research rc-378).  "
                 "The one flight measurement on record is far lower: AQUARIUS "
                 "on EQUULEUS (Artemis I) measured 91.7 +/- 1.0 s and 90.3 +/- "
                 "3.0 s at ~6 mN and under 14 W (Sekine, Ataka et al., Trans. JSASS "
                 "67(5), 274-284, 2024, Table 3, p. 282).\n"
                 "The point is not the Isp, which is terrible.  It is "
                 "isru_feed_kg_per_kg = 1.0: an asteroid supplies this propellant "
                 "DIRECTLY, with no electrolysis, no cryocooler and no 1.286 "
                 "stoichiometric markup.  Hydrolox needs 1.29 kg of water per kg "
                 "of propellant and a liquefaction plant; steam needs 1.00 and a "
                 "hotplate.  Whether 190 s bought that cheaply beats 452 s bought "
                 "expensively is a real question and the search now gets to "
                 "answer it per asteroid.  The $2/kg water is a SCENARIO with no stated grade, purity, quantity or delivery point, and the same input feeds the water ion row and ALICE's water (General_Research rc-577).  The 10 kg/N, 0.75 total efficiency and continuous scaling are model assumptions with no matched device; Mirtich (NASA TM-83489, p. 4) gives a historical power-dependent resistojet mass that includes the PPU and thermal rejection, a comparator only (General_Research rc-660).",
    },
    {
        "name":                  "Water  (gridded ion / ECR)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   7,
        "first_flight":          2023,   # Pale Blue water ion thruster
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "benign_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("benign_liquid"),
        "isru_feed_kg_per_kg":   1.0,
        "isru_feed_material":    "water",
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             900,
        "exhaust_vel_m_per_s":   900 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Water"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Water"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Water"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Water"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Ionise the steam instead of just heating it: Isp 800-1,000 s on "
                 "the same tank of water.  Pale Blue's 2023 flight on EYE was a water resistojet; its first successful in-orbit water ion operation is in its 2025 release.  The ESA and JAXA ECR systems this note once named are not identified, and their maturity is not recorded.  The 900 s, 0.35 and 80 kg/N are mission-model SCENARIOS: Nakagawa et al. (Acta Astronautica 157, 2019) measure at most 665 +/- 59 s, neutraliser neglected, on a miniature CubeSat ECR thruster (General_Research rc-659).  Same ISRU story as the resistojet at ~5× the "
                 "Isp, for a much larger power plant — which this pipeline sizes "
                 "and charges, so the trade is honest.",
    },
    {
        "name":                  "Hydrazine arcjet",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1993,   # Telstar 401, first-generation arcjets; MR-510 / A2100 came later
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             600,
        "exhaust_vel_m_per_s":   600 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Hydrazine"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Hydrazine"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Hydrazine"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Hydrazine"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Aerojet MR-510 class.  The first hydrazine arcjets, a first-generation kW-class system, flew on Telstar 401, launched December 1993 (Curren & Byers, NASA-TM-106695, NTRS 19950004443); the MR-510 was a later upgrade flown on Lockheed A2100 spacecraft (Hoskins et al., IEPC-2013-439, p. 2), the first of which, AMC-1, launched in 1996 (Lockheed Martin, 2006) (General_Research rc-763).  Largely displaced by Hall thrusters since.  600 s "
                 "on 2 kW is the top of the demonstrated range: NASA put the "
                 "state of the art at ~530 s mission-average at 1.6 kW on "
                 "hydrazine, set 600 s at 2-5 kW as its programme goal, and ran "
                 "a 2 kW thruster 300 h at 550 s on simulated hydrazine (Morren "
                 "& Curran, NASA TM-105149 / AIAA-91-2228).  Sits in the gap between chemical and true electric: "
                 "3× hydrazine's Isp at ~100 mN, so it needs far less power per "
                 "newton than a Hall thruster and far less patience than an ion "
                 "engine.  Ammonia arcjets reach ~500 s on a cheaper propellant.",
    },
    {
        "name":                  "Electrospray  (ionic liquid)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   8,
        "first_flight":          2016,   # LISA Pathfinder ST7-DRS colloid thrusters
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             1_650,
        "exhaust_vel_m_per_s":   1_650 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["EMI-BF4"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["EMI-BF4"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["EMI-BF4"]["cost_usd_per_kg"]
                                 * _COMPONENTS["EMI-BF4"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Ionic liquid extracted electrostatically from an "
                 "emitter array — no ionisation chamber, no pressurant.  The "
                 "row's propellant, EMI-BF4, is that of Accion's TILE-3, which "
                 "flies commercially (NASA SoA 2021, Table 4-8); the "
                 "no-neutraliser layout is this row's scenario.  The "
                 "class heritage is LISA Pathfinder's ST7-DRS, at micronewton "
                 "precision (2016), on different hardware: EMI-Im fed from "
                 "bellows, and one propellantless field-emission cathode "
                 "neutraliser per cluster (Anderson et al. 2018, Phys. Rev. D "
                 "98, 102005, Sec. II.A) (General_Research rc-957).  Isp 1,650 s at 450 µN on 20 W, TILE-3's "
                 "rating (NASA SoA 2021, Table 4-8; Accion's data sheet gives the same 450 µN at 20 W), from which "
                 "the 0.18 efficiency is computed; the 4,444 kg/N is the whole 2 kg wet module over 450 µN, and "
                 "NASA's table, at 2.25 kg, gives 5,000.  Until data contract 1.31.0 the row paired 2,500 s with "
                 "0.65 and 10,000 kg/N, no source's operating point and above the whole module's ratio "
                 "(General_Research rc-955, rc-956).  A room-temperature liquid tank, "
                 "but thrust per emitter is microscopic — scaling to a cargo "
                 "stage means millions of emitters, which is a manufacturing "
                 "problem, not a physics one.",
    },
    {
        "name":                  "FEEP  (indium field emission)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   8,
        "first_flight":          2018,   # IFM Nano demonstrator, 12 Jan 2018 (Krejci et al. 2018, sec. 3.1)
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "sublimating_solid",
        "tank_kg_per_L":         _tank_kg_per_L("sublimating_solid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             5_000,
        "exhaust_vel_m_per_s":   5_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Indium"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Indium"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Indium"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Indium"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Liquid indium wicked to a needle tip and field-evaporated.  "
                 "First flight 2018: ENPULSION's IFM Nano demonstrator launched "
                 "12 January 2018 (Krejci et al. 2018, sec. 3.1).  Until data "
                 "contract 1.30.0 it was 2016, cited to LISA Pathfinder, which "
                 "flew colloid and cold-gas microthrusters, and GOCE, which flew "
                 "xenon ion propulsion (General_Research rc-954).  "
                 "ENPULSION's IFM Nano flies on hundreds of smallsats.  Isp "
                 "5,000 s at 0.25 mN on about 30 W, one of Krejci et al.'s paired "
                 "operating points (2018, p. 3), gives the 0.20 efficiency; the "
                 "other, 0.42 mN at 3,200 s on 40 W, gives 0.17.  The data sheets "
                 "span 2,000-6,000 s (ENP2018-001 F.1) and 1,500-5,000 s (I.1).  "
                 "Until data contract 1.31.0 the row carried 6,000 s at 0.60, with "
                 "no paired point (General_Research rc-953).  The 2,500 kg/N is "
                 "the IFM Nano's 0.9 kg wet over 350 µN, rounded: the whole module, "
                 "PPU and propellant included, which the pipeline also sizes "
                 "separately (General_Research rc-952).  Still the high-Isp end of "
                 "the operational record, at ρ 7.31 kg/L in an unpressurised reservoir.  Thrust is tens of "
                 "micronewtons per emitter.  This is the high-Isp end of the "
                 "flown record, and the pipeline's power model is what stops it "
                 "running away with the answer.",
    },
    {
        "name":                  "PPT  (PTFE pulsed plasma)",
        "type":                  "electric",
        "status":                "operational",
        "trl":                   9,
        "first_flight":          1968,   # LES-6
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "sublimating_solid",
        "tank_kg_per_L":         _tank_kg_per_L("sublimating_solid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             1_000,
        "exhaust_vel_m_per_s":   1_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["PTFE"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["PTFE"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["PTFE"]["cost_usd_per_kg"]
                                 * _COMPONENTS["PTFE"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "A Teflon bar ablated by a capacitor discharge.  LES-6 used "
                 "one for station keeping in 1968 (Hamidian & Dahlgren, JPL TM "
                 "33-630, NTRS 19740002615, p. 1); EO-1, launched 21 Nov 2000 "
                 "(NASA Science, EO-1 mission page), flew a new-generation PPT "
                 "for over 26 h and 96,000 pulses of pitch control (Zalawski et "
                 "al., On-Orbit Testing of the EO-1 Pulsed Plasma Thruster, "
                 "NTRS 20030025690).  Isp ~1,000 s, solid propellant, no tank, "
                 "no valves, no feed system at all.  1,000 s is a generic point "
                 "inside EO-1's as-flown 650-1,400 s, and the 0.08 efficiency "
                 "is that unit's 8% (Zalawski et al., Table 1, p. 2).  It has "
                 "flown only as attitude control; no source here says why "
                 "(General_Research rc-759).  The 5,000 kg/N is a head-only "
                 "SCENARIO: EO-1's 4.95 kg is the integrated unit, two opposed "
                 "heads with their energy storage and electronics (NASA/TM-2000-"
                 "210340, p. 5), 5,756 kg/N at 860 µN s per pulse and 1 Hz "
                 "(Zalawski et al., Table 1), and the pipeline sizes a PPU on "
                 "top of it (General_Research rc-951).",
    },
    {
        "name":                  "Mercury ion  (RETIRED)",
        "type":                  "electric",
        "status":                "retired",
        "trl":                   9,
        "first_flight":          1970,   # SERT-II
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             4_200,
        "exhaust_vel_m_per_s":   4_200 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Mercury"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Mercury"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Mercury"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Mercury"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "SERT-II (1970) flew mercury bombardment ion thrusters "
                 "(Kerslake et al., Flight and Ground Performance of the SERT "
                 "II Thruster, NASA-TM-X-52848, NTRS 19700022477).  ATS-6's "
                 "stationkeeping experiment flew cesium, not mercury (Worlock "
                 "et al., ATS-6 Cesium Bombardment Engine North-South "
                 "Stationkeeping Experiment, NTRS 19760034957) "
                 "(General_Research rc-757).  Isp 4,200 s is SERT-II's flight "
                 "thruster, about 850 W and 28 mN (Kerslake et al., abstract); "
                 "until data contract 1.30.0 it was 3,000 s with no operating "
                 "point (General_Research rc-758).  ρ 13.53 "
                 "kg/L is still the best propellant storage density ever flown "
                 "and $60/kg is a fiftieth of xenon, so on this table's columns "
                 "alone it looks like the obvious winner.\n"
                 "It is banned.  The 2013 Minamata Convention on Mercury "
                 "prohibits it, and a 2019 attempt to fly a mercury-propelled "
                 "constellation was abandoned after the ionised-mercury plume "
                 "was shown to return to Earth's atmosphere.  status='retired' "
                 "keeps it out of the search permanently — it is here so that "
                 "the next person to notice the density has the answer already.",
    },
    {
        "name":                  "Solar sail  (photonic)",
        "type":                  "propellantless",
        "status":                "operational",
        "trl":                   8,
        "first_flight":          2010,   # IKAROS
        "restartable":           True,
        "propellantless":        True,
        "storage_class":         "propellantless",
        "tank_kg_per_L":         0.0,
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             np.inf,
        "exhaust_vel_m_per_s":   np.inf,
        "density_kg_per_L":      np.nan,
        "ref_cost_usd_per_kg":   0.0,
        "ref_cost_usd_per_L":    0.0,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "IKAROS (2010) was the first sail to be propelled by sunlight "
                 "(JAXA ISAS); LightSail 2 (2019) raised its own apogee by "
                 "7.2 km (The Planetary Society); NEA Scout (2022) separated "
                 "from SLS, but no contact was made, its sail deployment was "
                 "never confirmed, and it was considered lost (NASA status "
                 "update, 9 Dec 2022; NASA PDS); ACS3 (2024) demonstrated "
                 "composite booms (NASA).  Full references in CITATIONS.md "
                 "section 2 (General_Research rc-837).\n"
                 "Isp is infinite, which is exactly the problem: the rocket "
                 "equation says a sail moves any payload for zero propellant, "
                 "so an unguarded model reports an unbounded result.  Real sails "
                 "run ~0.1 mm/s² of characteristic acceleration at 1 AU — fine "
                 "for a 6 kg cubesat, meaningless for a hold of ore, and falling "
                 "as 1/r² besides.  propellantless=True makes Module 4 exclude "
                 "it.  Pricing sails properly needs a thrust-limited trajectory "
                 "solver, which is the same gap that keeps the EP stage sized to "
                 "a fixed thrust duration.",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # DEVELOPMENT, built and fired, not yet flown
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                  "Nuclear thermal  (LH2, NTP)",
        "type":                  "nuclear_thermal",
        "status":                "development",
        "trl":                   5,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "deep_cryogen",
        "tank_kg_per_L":         _tank_kg_per_L("deep_cryogen"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.05,   # bare LH2, no oxidiser to average against, the worst in the table
        "isp_vac_s":             900,
        "exhaust_vel_m_per_s":   900 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["LH2"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["LH2"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["LH2"]["cost_usd_per_kg"]
                                 * _COMPONENTS["LH2"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Heat hydrogen in a fission core: twice the Isp of the best "
                 "chemistry at full chemical thrust.  NERVA reactor tests through "
                 "early 1968 demonstrated ~800 s (vacuum-corrected); ~825 s was "
                 "the NERVA engine RATING, and the XE engine tests had not yet "
                 "run (NERVA program status reports, 1968).  The 900 s is "
                 "Borowski, McCurdy & Packard (NASA), IEEE Aerospace 2012, NTRS "
                 "20120003776: the NTR \"can achieve specific impulse (Isp) "
                 "values of ~900 seconds (s) or more\", and MCNP modelling of "
                 "the core gives ~894-940 s.  TRL 5 — the reactor physics is 60 years "
                 "proven and nothing has flown.\n"
                 "This row is the clearest case for the v1.9.0 tank model.  Bare "
                 "LH2 at 0.0708 kg/L pays 53% of its own mass in tankage and "
                 "0.05%/day in boil-off with no oxidiser to average against, so "
                 "a large part of the 900 s is handed straight back on a "
                 "multi-year mission.  Before v1.9.0 the model would have taken "
                 "the Isp and charged nothing for either.  The reactor's own "
                 "mass and cost are ALSO not modelled — so this row is still "
                 "optimistic, and gated out of the default search accordingly.",
    },
    {
        "name":                  "Nuclear electric  (NEP, xenon)",
        "type":                  "nuclear_electric",
        "status":                "development",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _XENON_TANK_KG_PER_KG * _COMPONENTS["Xenon"]["density_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             5_000,
        "exhaust_vel_m_per_s":   5_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Xenon"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Xenon"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Xenon"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Xenon"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "A fission reactor driving high-power ion or Hall thrusters. "
                 "The one architecture that breaks this pipeline's binding "
                 "constraint on electric propulsion — power at distance, which "
                 "PV loses as 1/r².  KRUSTY (2018) was a ground test of a "
                 "5 kW(thermal) prototype for a 1 kWe-class Kilopower system, "
                 "with electrical conversion shown only in part (Poston et "
                 "al., Nuclear Technology 206, 2020).  NASA's NEP maturation "
                 "plan quotes the NESC finding that most key NEP technologies "
                 "are at or below TRL 4 at "
                 "the component level and lower at subsystem and system level, "
                 "and sets the power system at 24 kg/kWe (threshold) and 13 "
                 "kg/kWe (target) for a 2-4 MWe vehicle, the figure this row "
                 "would need (Polzin et al., NASA/TP-20260001499, Table "
                 "2.1).\n"
                 "⚠️  Module 4 sizes electric power off the PV row and its 1/r² "
                 "term.  A nuclear source does not scale that way, so selecting "
                 "this propellant WITHOUT teaching the power model about it "
                 "would still charge a solar array's mass.  Gated out until "
                 "that is fixed; the row exists so the gap is visible.  The tank is "
                 "0.051 kg per kg of xenon, as Dawn flew it (data contract "
                 "1.32.0; Valentian, US 8,893,514 B2, column 1); the COPV "
                 "relation gave 0.0205.",
    },
    {
        "name":                  "Solar thermal  (LH2)",
        "type":                  "solar_thermal",
        "status":                "development",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "deep_cryogen",
        "tank_kg_per_L":         _tank_kg_per_L("deep_cryogen"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.05,
        "isp_vac_s":             800,
        "exhaust_vel_m_per_s":   800 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["LH2"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["LH2"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["LH2"]["cost_usd_per_kg"]
                                 * _COMPONENTS["LH2"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Concentrate sunlight onto a hydrogen heat exchanger: NTP's Isp "
                 "without the reactor.  Ground-tested by the USAF Solar Orbit "
                 "Transfer Vehicle programme in the 1990s; never flown.  The "
                 "only measured Isp on record is 680 s, an AFRPL hydrogen "
                 "thruster test (Boddy, Solar Rocket System Concept Analysis, "
                 "Rockwell for AFRPL, 1980, NTRS 19800022964).  800 s is a design "
                 "figure: 811 s for a 2800 K absorber (Woodcock & Byers, "
                 "Results of Evaluation of Solar Thermal Propulsion, NTRS "
                 "20030068437).  Suffers the same 1/r² starvation "
                 "as PV, so it is a near-Sun technology — which is the opposite "
                 "of where the main belt is.",
    },
    {
        "name":                  "Solar thermal steam  (water)",
        "type":                  "solar_thermal",
        "status":                "development",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "benign_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("benign_liquid"),
        "isru_feed_kg_per_kg":   1.0,
        "isru_feed_material":    "water",
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             190,
        "exhaust_vel_m_per_s":   190 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Water"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Water"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Water"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Water"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Honeybee Robotics' WINE ('World Is Not Enough') mined simulant, "
                 "boiled the water and thrusted on the steam inside a vacuum "
                 "chamber in 2018 — the only end-to-end asteroid-ISRU propulsion "
                 "demonstration there has ever been.  Isp ~190 s, no electrical "
                 "conversion loss, and 1.0 kg of asteroid water per kg of "
                 "propellant.  This is the propellant the concept of a "
                 "self-refuelling mining craft is actually built on, and it was "
                 "absent from this table until v1.9.0.",
    },
    {
        "name":                  "VASIMR  (argon, variable Isp)",
        "type":                  "electric",
        "status":                "development",
        "trl":                   5,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _tank_kg_per_L("mild_cryogen"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   _LAR_BOILOFF_PCT_PER_DAY,
        "isp_vac_s":             4_000,
        "exhaust_vel_m_per_s":   4_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["ArgonLIQ"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["ArgonLIQ"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["ArgonLIQ"]["cost_usd_per_kg"]
                                 * _COMPONENTS["ArgonLIQ"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Ad Astra's VX-200SS ran 100 hours at 80 kW in 2021.  RF-heated "
                 "plasma in a magnetic nozzle, and the headline feature is "
                 "throttleable Isp — trade thrust against efficiency in flight, "
                 "which is precisely the freedom a fixed-Isp table cannot "
                 "express.  Modelled here at a single 4,000 s point, which "
                 "understates it; capturing the variable-Isp advantage needs the "
                 "same trajectory optimiser the sails do.\n"
                 "Cryogenic argon feed, because a 100 kW-class stage moves "
                 "propellant by the tonne and no COPV is a sensible way to carry "
                 "tonnes of a gas this light.  v1.10.0: it therefore pays "
                 "cryogenic boil-off, which it was exempt from before.  The 4,000 s and 0.50 are a mission-model SCENARIO: VX-200's measured argon point at 200 kW is 4,900 +/- 300 s, 72 +/- 9% and 5.8 +/- 0.4 N (Squire et al., IEPC-2011-154, p. 1).  The ~300 kg behind 53 kg/N has no recorded source or mass boundary, against a full-system mass study (Squire et al., IEPC-2013-149).  VX-200SS's endurance record is 88 continuous hours at 80 kW (Chang Diaz et al., IEPC-2022-525, pp. 1 and 9), a different benchmark from VX-200's performance (General_Research rc-661).",
    },
    {
        "name":                  "Argon  (Hall / ion, cryogenic)",
        "type":                  "electric",
        "status":                "development",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _tank_kg_per_L("mild_cryogen"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   _LAR_BOILOFF_PCT_PER_DAY,
        "isp_vac_s":             1_500,
        "exhaust_vel_m_per_s":   1_500 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["ArgonLIQ"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["ArgonLIQ"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["ArgonLIQ"]["cost_usd_per_kg"]
                                 * _COMPONENTS["ArgonLIQ"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "v1.10.0.  The other half of the argon split — same 1,500 s Hall "
                 "thruster as the operational row, fed from a liquid tank at "
                 "87.3 K instead of an 18 MPa bottle.  It is the architecture a "
                 "multi-tonne stage would actually want: 1.395 kg/L against "
                 "0.3135 buys a 2.1% tank against 22.0%, which is the single "
                 "biggest storage swing in this table.\n"
                 "DEVELOPMENT, not operational, and the distinction is the point. "
                 "Liquid argon is routine on the ground and has never flown on a "
                 "spacecraft; no EP system has ever carried a cryogen.  Tagging "
                 "it operational would let the default search fly an article "
                 "nobody has built, which is exactly what the pre-v1.10.0 argon "
                 "row did by accident.  The honest version of that row is these "
                 "two, and the tank saving now costs what it really costs: "
                 "boil-off over a multi-year hold, on the same terms as every "
                 "other cryogen here.",
    },
    {
        "name":                  "MPD  (lithium magnetoplasmadynamic)",
        "type":                  "electric",
        "status":                "development",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "storable_liquid",
        "tank_kg_per_L":         _tank_kg_per_L("storable_liquid"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             4_000,
        "exhaust_vel_m_per_s":   4_000 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["Lithium"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["Lithium"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["Lithium"]["cost_usd_per_kg"]
                                 * _COMPONENTS["Lithium"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Lithium Lorentz Force Accelerator — the highest thrust density "
                 "of any electric thruster, and the only class that could plausibly "
                 "move hundreds of tonnes.  Polk et al. (IEPC-2024-841, pp. 2 and 6) summarise Princeton's facility capability up to 100 kWe and MAI results at 150 kW (44% at 3,724 s) and 200 kW (50% at 4,240 s); they name no RIAME test.  Both points are the MAI thrusters', not Princeton's; RIAME MAI's own account is Tikhonov et al. (IEPC-97-117, p. 728), a test to 130 kW with JPL participation (General_Research rc-967).  The 4,000 s, 0.40 and 40 kg/N are SCENARIOS, the last with no like-for-like source (General_Research rc-774).  NASA/TP-20260001499 (pp. 247-248) estimates a 200 kg thruster at 1 MWe and expects 4,000-7,000 s at about 60%, 6.5-11.4 kg/N on those pairings: a conceptual design, not a measured mass.  JPL ran a prototype to 120 kW in February 2026 (NASA, 28 Apr 2026), with no mass or thrust given (General_Research rc-968).  ρ 0.534 kg/L is lithium's room-temperature solid density, the launch state; the same NASA concept carries it solid at launch and liquid at low pressure in flight, about 0.513 kg/L at freezing (NASA-CR-135141, Table LI), which is 4% more tank on this table's coefficient.  The 0.025 kg/L tank models neither the melt, its heaters nor free volume: a SCENARIO (General_Research rc-969).  It needs megawatts to be interesting, "
                 "which is why it is bracketed with NEP rather than with PV.",
    },
    {
        "name":                  "Metal / water  (ALICE, Al + H2O)",
        "type":                  "bipropellant",
        "status":                "development",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "solid_motor",
        "tank_kg_per_L":         _al_water["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   0.5,
        "isru_feed_material":    "water",
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             210,
        "exhaust_vel_m_per_s":   210 * G0_M_S2,
        "density_kg_per_L":      _al_water["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _al_water["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _al_water["ref_cost_usd_per_kg"] * _al_water["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Nano-aluminium burnt in water — Purdue/NASA ALICE flew a "
                 "sounding rocket on 7 Aug 2009 (Pourpoint et al. 2012, Int. J. "
                 "Aerospace Eng. 874076, sec. 7).  Isp 210 s is that paper's "
                 "peak Isp calculated from ground-test data and offered as the "
                 "estimate for the flight, not an in-flight measurement.  It is "
                 "near the IDEAL value "
                 "(207 s sea level / 230 s vacuum at 1000 psia, 74.5% active "
                 "Al); static motor tests delivered 56 / 83 / 133 s in 1.91 / "
                 "3.81 / 7.62 cm motors, 27-64% of ideal and rising with size "
                 "(Risha et al. 2014, J. Propulsion & Power, Sec. I and Table "
                 "7) (General_Research rc-755).  BOTH components "
                 "are a PROSPECTIVE asteroid feedstock, an assumption and "
                 "not a demonstrated route: Cannon, Gialich & Acain (2023, "
                 "Planet. Space Sci. 225, 105608) say aluminium, among the "
                 "base metals, can be chemically reduced from asteroid "
                 "material, with no ALICE process, yield or energy, and no "
                 "source is attached for recovering water from "
                 "phyllosilicates (General_Research rc-863).  isru_feed is 0.5 "
                 "because half the mixture is metal, which this pipeline does "
                 "not yet model refining — so the figure is a placeholder for "
                 "the water half only and the row is gated out.",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CONCEPT, designed, or demonstrated only as physics
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                  "Li / F2 / H2  (tripropellant)",
        "type":                  "tripropellant",
        "status":                "concept",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _lifh["tank_kg_per_L"],
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.04,
        "isp_vac_s":             542,
        "exhaust_vel_m_per_s":   542 * G0_M_S2,
        "density_kg_per_L":      _lifh["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _lifh["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _lifh["ref_cost_usd_per_kg"] * _lifh["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "542 s is this combination's calculated theoretical maximum "
                 "(Arbit et al., NASA-CR-72325, 1968); Rocketdyne's test "
                 "firings achieved 509 lbf-s/lbm, about 509 s (NASA-CR-110530, "
                 "1970, Sec. 3.3.4; General_Research rc-485).  It is in "
                 "this table as the ceiling of chemistry, so that '452 s is the "
                 "best chemical Isp' is not quietly assumed.\n"
                 "It will never fly.  The exhaust is hydrogen fluoride, the "
                 "oxidiser is liquid fluorine, and the fuel is molten lithium; "
                 "the ground handling is beyond hazardous and into "
                 "unpermittable.  status='concept' at TRL 3 despite a real "
                 "firing, because engineering feasibility is not the binding "
                 "constraint here.",
    },
    {
        "name":                  "CO / LOX  (carbonaceous ISRU)",
        "type":                  "bipropellant",
        "status":                "concept",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "mild_cryogen",
        "tank_kg_per_L":         _co_lox["tank_kg_per_L"],
        # NOT declared ISRU-makeable, despite being the entry here most obviously
        # aimed at it.  The feed is set by the body's CARBON fraction, not by a
        # flat regolith ratio: 1 kg of propellant at O/F 0.57 is 0.637 kg of CO,
        # which is 0.274 kg of carbon, so a 3 wt% carbonaceous body owes ~9 kg of
        # rock per kg burnt, and a 1 wt% body owes 27.  Module 4 has no
        # carbon-fed ISRU path, and stating a single number here would be
        # inventing one rather than deriving it, exactly as with methalox.
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.012,
        "isp_vac_s":             260,
        "exhaust_vel_m_per_s":   260 * G0_M_S2,
        "density_kg_per_L":      _co_lox["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _co_lox["ref_cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _co_lox["ref_cost_usd_per_kg"] * _co_lox["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Carbon monoxide burnt in oxygen, both from carbonaceous "
                 "regolith or a CO2 atmosphere.  Isp ~260 s — poor, and below "
                 "the ~300 s NASA gives for CO burnt directly (Hepp, Landis & "
                 "Kubiak, NASA TM-103728, 1991), so a conservative engineering "
                 "value; subscale CO/O2 tests reached steady combustion at the "
                 "optimum O/F of 0.55 (Linne, NASA TM-107267, 1996) — but it is "
                 "the only chemical bipropellant makeable from a C-type asteroid "
                 "without any hydrogen at all, which matters because hydrogen is "
                 "the scarce element out there, not carbon or oxygen.  Studied "
                 "extensively for Mars (Zubrin); never built.  The asteroid half is theory: Ganguly & Saxena (Space Manufacturing 7, NTRS 19910015908, abstract, p. 97) compute ~135 g of volatiles per kg of a fixed-composition C2 chondrite at 1 bar and 400-800 C, CO among them, an equilibrium calculation with no recovery process, oxygen route or energy, and a C2 chondrite does not map one-to-one onto the C taxonomic class (General_Research rc-662).\n"
                 "The ISRU columns are deliberately null — see the comment "
                 "above them.  This is the row where 'obviously ISRU' and "
                 "'this model can price it' come apart.",
    },
    {
        "name":                  "Mass driver  (regolith reaction mass)",
        "type":                  "kinetic",
        "status":                "concept",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "sublimating_solid",   # raw rock in a hopper; no pressure vessel
        "tank_kg_per_L":         _tank_kg_per_L("sublimating_solid"),
        "isru_feed_kg_per_kg":   1.0,
        "isru_feed_material":    "regolith",
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             306,     # 3 km/s slug velocity / g0; see notes
        "exhaust_vel_m_per_s":   3_000,
        "density_kg_per_L":      2.000,   # loose regolith bulk density
        "ref_cost_usd_per_kg":   0.10,    # the rock is free; this is handling
        "ref_cost_usd_per_L":    0.20,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Electromagnetically accelerate buckets of raw regolith and "
                 "throw them overboard.  O'Neill and Snow built a working "
                 "prototype at Princeton in 1977 (40 g); the concept predates "
                 "every other entry in this table as an asteroid-mining "
                 "proposal, and it was missing from it.\n"
                 "Isp is a derived equivalence, not a chemistry: a 3 km/s slug "
                 "velocity is 3,000/9.807 = 306 s.  The reaction mass is the "
                 "asteroid, so isru_feed_material='regolith' at 1.0 and the "
                 "$/kg is handling only.  What it costs is POWER, continuously, "
                 "and its thrust is a stream of discrete impulses — neither of "
                 "which this pipeline's propulsion model can express, hence "
                 "concept and gated.",
    },
    {
        "name":                  "Nuclear pulse  (Orion)",
        "type":                  "nuclear_pulse",
        "status":                "concept",
        "trl":                   2,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "solid_motor",
        "tank_kg_per_L":         _tank_kg_per_L("solid_motor"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             10_000,
        "exhaust_vel_m_per_s":   10_000 * G0_M_S2,
        "density_kg_per_L":      1.500,
        # ORDER-OF-MAGNITUDE ESTIMATE.  A pulse unit is mostly tungsten/
        # polyethylene propellant around a small fissile core, so the average
        # $/kg is nowhere near the ~$4-6M/kg of weapons-grade plutonium
        # itself, but there is no commodity price for a nuclear shaped
        # charge, and there will not be one.  $50k/kg is a placeholder that
        # keeps the row from looking cheap; do not read it as a quote.
        "ref_cost_usd_per_kg":   50_000.0,
        "ref_cost_usd_per_L":    75_000.0,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Detonate shaped nuclear charges against a pusher plate. "
                 "Designed in full engineering detail by General Atomics "
                 "1957-1965 (studies began in 1957, government support in "
                 "1958: GA-4891, Nuclear Pulse Vehicle Study, 1964) — Dyson "
                 "and Taylor's programme produced vehicle layouts, not "
                 "sketches — and killed by the 1963 Partial Test Ban Treaty.  "
                 "GA's large direct-launch vehicles were designed for "
                 "4,000-6,000 s; 10,000 s is the top of the ~3,000-10,000 s "
                 "range for external pulse propulsion (Schmidt, Bonometti & "
                 "Morton, AIAA 2000-3856).  Isp that high at MEGANEWTON thrust is the only "
                 "entry here that is both high-Isp and high-thrust, which is why "
                 "it keeps being revisited.  TRL 2 and permanently "
                 "unpermittable; present because 'never designed' would be false.",
    },
    {
        "name":                  "Direct fusion drive",
        "type":                  "fusion",
        "status":                "concept",
        "trl":                   2,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _tank_kg_per_L("supercritical_gas", 10.0),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             10_000,
        "exhaust_vel_m_per_s":   10_000 * G0_M_S2,
        "density_kg_per_L":      0.100,
        # Galea et al. (J. Fusion Energy 42:4, 2023, p. 10) assume 3He at
        # $15M/kg and deuterium at ~$14,000/kg; at their 1:1 fuel ratio read as
        # one 3He per D (60% 3He by mass) the blend is $9.0M/kg, and $7.5M/kg
        # read by mass.  A reactor-cost assumption, not a quote; there is no
        # market, and world He-3 supply is a few kg a year from tritium decay.
        # $1M/kg, on an uncited $1,400-2,000 per gram, until 1.31.0 (rc-575).
        "ref_cost_usd_per_kg":   9_000_000.0,
        "ref_cost_usd_per_L":    900_000.0,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Princeton Plasma Physics Lab's PFRC-2 field-reversed "
                 "configuration, aneutronic D-He3, studied under NASA NIAC. "
                 "Isp 10,000+ s at ~5 N/MW.  TRL 2: the confinement scheme is "
                 "under experimental test and net-positive fusion of any kind "
                 "has not been demonstrated in a flight-relevant device.  Cost $9.0M/kg: Galea et al. (J. Fusion Energy 42:4, 2023) assume 3He at $15M/kg and deuterium at ~$14,000/kg (p. 10) and a 1:1 fuel ratio in their example (Fig. 7, p. 5), read here as one 3He per D, 60% 3He by mass; read by mass it is $7.5M/kg, and they allow 3He:D up to 3:1 (p. 6).  A reactor-economics assumption, not a quote.  $1M/kg, on an uncited He-3 price, until data contract 1.31.0 (General_Research rc-575).  Density 0.100 kg/L is a SCENARIO: no D-He3 blend, temperature or pressure is stated for it, and the 10 MPa COPV is the generic supercritical-gas model.  The tank fraction goes as its inverse, 0.383 kg/kg here, 0.765 at 0.05 kg/L and 0.191 at 0.20 (General_Research rc-689).",
    },
    {
        "name":                  "Antimatter-catalysed",
        "type":                  "antimatter",
        "status":                "concept",
        "trl":                   1,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "supercritical_gas",
        "tank_kg_per_L":         _tank_kg_per_L("supercritical_gas", 10.0),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     _LOW_THRUST_DV_PENALTY,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             100_000,
        "exhaust_vel_m_per_s":   100_000 * G0_M_S2,
        "density_kg_per_L":      0.100,
        # $62.5 trillion per GRAM of antiprotons is Gerrish & Schmidt's
        # estimate (NTRS 19990080056, abstract), which is 6.25e16 USD/kg, not
        # the 1e15 an earlier draft of this row carried (rc-540).
        # The whole propellant load is not antimatter (a few micrograms
        # initiate microfission in a much larger charge), so this is the
        # antihydrogen price applied as if it were, i.e. an upper bound and
        # explicitly not a mission cost.
        "ref_cost_usd_per_kg":   6.25e16,
        "ref_cost_usd_per_L":    6.25e15,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Antiproton-initiated microfission (Penn State AIMStar, NASA "
                 "NIAC).  The Isp column is the reason it appears in every "
                 "propulsion survey; the cost column is the reason it appears in "
                 "no mission plan.  Antiprotons cost an estimated $62.5 trillion "
                 "per gram, $62.5 million per microgram, under current "
                 "infrastructure (Gerrish & Schmidt 1999, NTRS 19990080056, "
                 "abstract): the 6.25e16 USD/kg here, applied to the whole load "
                 "as an upper bound.  A historical production-cost estimate, not a "
                 "market price; until data contract 1.31.0 this note said "
                 "antihydrogen near $10^15/kg, 62.5 times below the cell "
                 "(General_Research rc-540).  World annual production is "
                 "measured in nanograms.  TRL 1.  It is here to close the table "
                 "at the physical ceiling.  Density 0.100 kg/L is a SCENARIO for an undefined propellant: it is not said whether it is the antimatter trigger, the microfission charge or a combined load, and no storage medium is defined.  The tank fraction goes as its inverse, 0.383 kg/kg here, 0.765 at 0.05 kg/L and 0.191 at 0.20 (General_Research rc-690).",
    },
    {
        "name":                  "Magnetic sail / electric sail",
        "type":                  "propellantless",
        "status":                "concept",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        True,
        "storage_class":         "propellantless",
        "tank_kg_per_L":         0.0,
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             np.inf,
        "exhaust_vel_m_per_s":   np.inf,
        "density_kg_per_L":      np.nan,
        "ref_cost_usd_per_kg":   0.0,
        "ref_cost_usd_per_L":    0.0,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Deflect the solar WIND rather than sunlight — Zubrin's "
                 "magsail, or Janhunen's electric sail with charged tethers. "
                 "Thrust per kilogram of hardware beats a photon sail beyond "
                 "~1 AU because solar-wind dynamic pressure falls more slowly "
                 "than the model's PV does.  ESTCube-1 (2013) and Aalto-1 "
                 "failed to deploy their tethers, so nothing has been "
                 "demonstrated in flight.  Excluded by propellantless=True for "
                 "the same reason as the photon sail.",
    },
    {
        "name":                  "Momentum-exchange tether",
        "type":                  "propellantless",
        "status":                "concept",
        "trl":                   4,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        True,
        "storage_class":         "propellantless",
        "tank_kg_per_L":         0.0,
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.0,
        "isp_vac_s":             np.inf,
        "exhaust_vel_m_per_s":   np.inf,
        "density_kg_per_L":      np.nan,
        "ref_cost_usd_per_kg":   0.0,
        "ref_cost_usd_per_L":    0.0,
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "A rotating tether catches a payload and throws it, moving "
                 "momentum between cargoes instead of expending propellant. "
                 "YES2 (2007) deployed 31.7 km of tether and reentered a "
                 "capsule; HASTOL and MXER were studied to PDR.  Genuinely "
                 "propellantless for a two-way traffic pattern, which is exactly "
                 "what a mining programme is — but it is INFRASTRUCTURE with its "
                 "own capital cost and orbit, not a propellant a spacecraft "
                 "carries, and this pipeline has no way to amortise a facility "
                 "across missions.  That is the modelling gap, not the physics.",
    },
    {
        "name":                  "Beamed laser-thermal  (H2)",
        "type":                  "beamed_energy",
        "status":                "concept",
        "trl":                   3,
        "first_flight":          None,
        "restartable":           True,
        "propellantless":        False,
        "storage_class":         "deep_cryogen",
        "tank_kg_per_L":         _tank_kg_per_L("deep_cryogen"),
        "isru_feed_kg_per_kg":   None,
        "isru_feed_material":    None,
        "dv_penalty_factor":     1.0,
        "boiloff_pct_per_day":   0.05,
        "isp_vac_s":             900,
        "exhaust_vel_m_per_s":   900 * G0_M_S2,
        "density_kg_per_L":      _COMPONENTS["LH2"]["density_kg_per_L"],
        "ref_cost_usd_per_kg":   _COMPONENTS["LH2"]["cost_usd_per_kg"],
        "ref_cost_usd_per_L":    _COMPONENTS["LH2"]["cost_usd_per_kg"]
                                 * _COMPONENTS["LH2"]["density_kg_per_L"],
        "yfinance_proxy":        None,
        "reference_year":        _REF_YEAR_PROP,
        "notes": "Leave the power plant at home and beam it: NTP's Isp with no "
                 "reactor aboard.  The 900 s is a SCENARIO: the 2022 McGill "
                 "laser-thermal Mars study (Duplay et al., Acta Astronautica "
                 "192) assumes 3,000 s within a stated 1,000-3,000 s range, so "
                 "it does not support 900 s, and no Kare publication is "
                 "identified behind the figure (General_Research rc-842).  Same "
                 "amortisation problem as the tether — the expensive part is a "
                 "ground or orbital laser array shared across missions, which "
                 "this pipeline cannot represent.",
    },
]


# THE TWO DIALS EVERY ROW INHERITS, SAID ON THE ROW (General_Research rc-361,
# rc-586).  The economicspace verification worksheet reads a row's `notes` to
# trace each of its inputs, so a factor the comments above explain but the
# row does not name is a factor the worksheet cannot back.
for _row in PROPELLANTS_REFERENCE:
    if _row["dv_penalty_factor"] == _LOW_THRUST_DV_PENALTY:
        _row["notes"] += ("  dv_penalty_factor 1.5 is a SCENARIO PROXY applied to "
                          "every leg: the one anchor is Earth escape, ~3.2 km/s "
                          "impulsive against 5-6 km/s low-thrust, 1.56-1.88x "
                          "(Woodcock 2000, NTRS 20000085870, p. 7) (General_Research "
                          "rc-361).")
    _mult = _STORAGE_CLASS_TANK_MULT.get(_row["storage_class"])
    if _mult:
        _row["notes"] += ("  tank_kg_per_L is the %s multiplier, %.2f, on the "
                          "0.025 kg/L base: both are engineering scenarios, "
                          "each anchored on one article (General_Research rc-585, "
                          "rc-586)." % (_row["storage_class"], _mult))

say(f"OK  Propellant reference loaded - {len(PROPELLANTS_REFERENCE)} fuel systems "
      f"({sum(1 for p in PROPELLANTS_REFERENCE if p['status'] == 'operational')} operational, "
      f"{sum(1 for p in PROPELLANTS_REFERENCE if p['status'] == 'development')} development, "
      f"{sum(1 for p in PROPELLANTS_REFERENCE if p['status'] == 'concept')} concept, "
      f"{sum(1 for p in PROPELLANTS_REFERENCE if p['status'] == 'retired')} retired)")
