# -*- coding: utf-8 -*-
"""What it costs to put a kilogram somewhere, and to bring one home.

NEW IN v0.3.0.  Moved from economicspace `modules/mineral_value.py` (Stage 2,
pipeline_version 1.9.0), where it had been since v1.2.0.

WHY IT MOVED.  That block opened by saying what it was:

    Constants below are cross-referenced to Module 3.  They are duplicated
    rather than imported because Module 2 runs BEFORE Module 3 in the pipeline
    order (and in the concatenated master.py), so the tables are not in scope.
    If you change one of these, change it in Module 3 too.

Every Δv in it was a row of `DELTA_V_REFERENCE` retyped by hand, the launch
price was a `LAUNCH_VEHICLES_REFERENCE` row, and three of the downleg cost
lines were `OPERATIONAL_COSTS_REFERENCE` rows.  A manual-sync instruction over
nine duplicated numbers.

The justification died when Stage 3 became this package.  A pip-installed
package has no position in a pipeline: economicspace installs it before any
stage's code runs, so Module 2 can import it exactly as Module 4 does.  The reason for the second copy was concatenation order, and
concatenation order stopped applying.

Nothing here knows what an asteroid is.  "Cost of putting 1 kg of payload at
`destination`, launched from Earth" is this package's own scope sentence.

WHAT IS DERIVED AND WHAT IS TYPED, WHICH IS THE PART TO READ.  The rule is
**derive everything that agrees with a table, type what does not, and assert
the difference so it cannot drift quietly.**

| | |
|---|---|
| every Δv in `DELIVERY_CHAINS` | `DELTA_V_REFERENCE` lookup |
| the LEO launch price | `LAUNCH_VEHICLES_REFERENCE`, chosen by a stated rule that is asserted at import |
| building the stages each chain expends (v0.4.0) | `OPERATIONAL_COSTS_REFERENCE` values, and the hydrolox row's price |
| capsule, TPS and recovery | `OPERATIONAL_COSTS_REFERENCE` rows |
| what a Mars entry discards, per kg (v0.23.0) | three `OPERATIONAL_COSTS_REFERENCE` rows, blended by two typed shares |
| 4 of the 7 downleg departure burns | `DELTA_V_REFERENCE`, one of them a sum |
| a LEO deorbit burn, a GTO perigee-lowering burn, and TEI out of low lunar orbit | **typed: no row exists** |
| the GEO deorbit burn | **typed: 1,490 against the row's 1,488** |
| `TUG_ISP_S` | **typed: 465 s against the table's 452** |
| four structural fractions, and the two Mars EDL discard shares | **typed: not quantities these tables carry** |

⚠️  EVERY ONE OF THOSE EXCEPTIONS IS ASSERTED AT IMPORT, against the value the
table held when it was written.  That is the difference between a discrepancy
that is documented and one that is checked: the comments below cannot go
stale silently, because the row moving under them raises rather than being
absorbed.  A number nothing checks is a number waiting to rot.

⚠️  AND NONE OF THE EXCEPTIONS IS A TIDY-UP WAITING TO HAPPEN.  Snapping
`TUG_ISP_S` to the table moves the delivered price 2.96% to 5.21% depending on
destination, and snapping the GEO deorbit burn changes what platinum is worth
at GEO.  Those are published numbers downstream; each is a release with a
re-measurement behind it, not a refactor.

⚠️  EVERY INPUT IS THE CENTRE OF ITS BAND, NOT AN END.  (v0.4.0.)  A delivered
price is revenue, so an input read at its high end would flatter the business
case and one read at its low end would understate it.  This module reads the
same central figure everything else in the package does: the launch table's
headline, which is the geometric centre of its band, and each operational
row's `value`, which is the figure economicspace's Module 4 prices the same
hardware at.  One number per quantity, so the two stages cannot disagree
about what a lander costs.

⚠️  THIS MODULE IS NOT A SEVENTH REFERENCE TABLE, and must not become one
casually.  `build_catalog()` writes the same seven CSVs it wrote at v0.2.0.
Adding a CSV here would move `pipeline_version`, restamp every output, and
oblige economicspace to re-run a stage that re-fetches live prices — the one
operation its own notes call unrecoverable.  This is a DERIVATION over the
tables, like `rocket.py` and `query.py`, not data.

⚠️  `math.exp`, NOT `np.exp`, AND THAT IS LOAD-BEARING.  `rocket.py` is the
vectorised entry point and this is the scalar one, and they are not
interchangeable here: the consumer's releases are argued from bit-identity, and
the two libraries are free to round the last bit differently.  The exponential
below is the one economicspace has been running since its v1.2.0.  Do not
"unify" this with `propellant_mass_for_dv`.
"""

import math
from typing import Dict, List, Optional, Tuple

from ._log import say
from .deltav import DELTA_V_REFERENCE
from .operations import OPERATIONAL_COSTS_REFERENCE
from .propellants import PROPELLANTS_REFERENCE
from .units import G0_M_S2
from .vehicles import LAUNCH_VEHICLES_REFERENCE


# ─────────────────────────────────────────────────────────────────────────────
# READING THE TABLES
# ─────────────────────────────────────────────────────────────────────────────
# Three lookups, each of which raises at IMPORT if the row it names has gone.
# That is the house pattern: a renamed row should fail the import of anything
# that depends on it, loudly and next to the name, rather than fall through a
# `.get(..., default)` into a plausible wrong number.

_DV_BY_SEGMENT: Dict[str, int] = {r["segment"]: r["dv_m_per_s"]
                                  for r in DELTA_V_REFERENCE}


def _dv(segment: str) -> float:
    """The Δv of one named `DELTA_V_REFERENCE` segment, m/s.

    Returns a float even though the table stores ints, because the chains are
    built of floats and a chain that silently produced an int would change the
    dtype of a consumer's output column.
    """
    if segment not in _DV_BY_SEGMENT:
        raise KeyError(
            "delivery.py needs the delta-v segment %r and DELTA_V_REFERENCE no "
            "longer has it.  A renamed segment is a breaking change for the "
            "delivery chains: fix the name here in the same commit."
            % (segment,))
    return float(_DV_BY_SEGMENT[segment])


def _ops(category: str) -> float:
    """One named `OPERATIONAL_COSTS_REFERENCE` value."""
    for row in OPERATIONAL_COSTS_REFERENCE:
        if row["category"] == category:
            return float(row["value"])
    raise KeyError(
        "delivery.py needs the operational row %r and it is gone." % (category,))


def _propellant_isp_vac_s(name: str) -> float:
    """One named `PROPELLANTS_REFERENCE` vacuum Isp, s."""
    for row in PROPELLANTS_REFERENCE:
        if row["name"] == name:
            return float(row["isp_vac_s"])
    raise KeyError(
        "delivery.py needs the propellant %r and it is gone." % (name,))


def _vehicle_usd_per_kg_to_leo(name: str,
                               column: str = "usd_per_kg_to_leo") -> float:
    """One named `LAUNCH_VEHICLES_REFERENCE` launch price."""
    for row in LAUNCH_VEHICLES_REFERENCE:
        if row["name"] == name:
            return float(row[column])
    raise KeyError(
        "delivery.py needs the launch vehicle %r and it is gone." % (name,))


def _propellant_usd_per_kg(name: str) -> float:
    """One named `PROPELLANTS_REFERENCE` reference price, $/kg.

    The STATIC reference price, not a live-merged one: this module is imported
    at load time and must not depend on what a build fetched.
    """
    for row in PROPELLANTS_REFERENCE:
        if row["name"] == name:
            return float(row["ref_cost_usd_per_kg"])
    raise KeyError(
        "delivery.py needs the propellant %r and it is gone." % (name,))


# ─────────────────────────────────────────────────────────────────────────────
# THE LEO PRICE: WHAT THE BUYER COULD BOOK INSTEAD, TODAY
# ─────────────────────────────────────────────────────────────────────────────
# A delivered price is the launch cost a kilogram already in space AVOIDS, so
# the right LEO price is the buyer's cheapest real alternative ON THE MARKET
# TODAY.  Stated as a rule rather than a name, so that "why this vehicle" has
# an answer that is not taste:
#
#   status == operational                    it flies
#   availability == open                     a Western buyer can book it
#   price_basis in (published, contract)     the price is the launcher's own,
#                                            not a rival's estimate or a target
#   -> the lowest headline `usd_per_kg_to_leo`, the centre of its band
#
# That is FALCON HEAVY (EXPENDABLE): SpaceX's $150M (2017) to the $178M NASA
# paid for Europa Clipper's, for 63.8 t, centred at $2,555/kg.  Until v0.8.0
# the band's top was the $150M carried to 2026 ($159M) and the centre
# $2,414/kg; `delivered_cost_usd_per_kg(dest, 2414.0)` reproduces every
# v0.4.0-v0.7.0 price bit for bit.  What the rule excludes, and why each is
# not an oversight:
#
#   New Glenn     $1,922/kg centred on a $68-110M range whose bottom is Rocket
#                 Lab's ESTIMATE of Blue Origin's price (`reported`), not a
#                 quote.  If Blue Origin publishes a price, this is the row
#                 that should win.
#   Starship      not operational.
#   Kinetica-2    $4,167/kg, and `restricted`.
#   Falcon 9 (reusable)  the anchor until v0.4.0, $4,253/kg.  The deepest
#                 flight record, but not the cheapest thing a buyer can book,
#                 and this comment once claimed it was.
#
# ⚠️  63.8 t HAS NEVER BEEN FLOWN ON A FALCON HEAVY.  It is SpaceX's rated
# figure against its own list price, which is what a buyer would be quoted.
#
# ⚠️  THE RULE IS ASSERTED AT IMPORT, NOT MERELY DOCUMENTED.  If a table edit
# makes a different row win — a price change, a new vehicle, Starship going
# operational — import raises and names it, rather than every in-space price
# downstream moving without anybody deciding it should.  Same contract as
# `_CHAIN_DV_AT_MOVE` below.
_ANCHOR_PRICE_BASES = ("published", "contract")


def leo_anchor_candidates() -> List[dict]:
    """The launch rows the LEO-price rule chooses among, cheapest first."""
    rows = [r for r in LAUNCH_VEHICLES_REFERENCE
            if r["status"] == "operational"
            and r["availability"] == "open"
            and r["price_basis"] in _ANCHOR_PRICE_BASES
            and math.isfinite(r["usd_per_kg_to_leo"])]
    return sorted(rows, key=lambda r: r["usd_per_kg_to_leo"])


LEO_LAUNCH_VEHICLE = "Falcon Heavy (expendable)"
LEO_LAUNCH_USD_PER_KG = _vehicle_usd_per_kg_to_leo(LEO_LAUNCH_VEHICLE)
_ANCHOR_WINNER = leo_anchor_candidates()[0]["name"]
if _ANCHOR_WINNER != LEO_LAUNCH_VEHICLE:
    raise AssertionError(
        "The LEO-price rule now selects %r, not %r.  A launch row has moved "
        "under delivery.py, and that re-prices every in-space destination "
        "downstream.  Re-read the rule's comment, decide, then change "
        "LEO_LAUNCH_VEHICLE deliberately and tell economicspace."
        % (_ANCHOR_WINNER, LEO_LAUNCH_VEHICLE))

# 🚨  TYPED, AND IT DOES NOT EQUAL THE TABLE'S OWN HYDROLOX ROW.  This is the
# one number here that looks derivable and is not, so it is worth reading
# before "fixing" it.
#
# `PROPELLANTS_REFERENCE` carries hydrolox at **452 s**, the RS-25 / RL-10
# datasheet figure.  The chains fly **465 s**, the top of the 450-465 s band a
# cryogenic UPPER STAGE is quoted over, which is the right figure for a tug
# and is what economicspace's published in-space prices were computed with.
#
# ⚠️  DERIVING IT IS A MODEL CHANGE, NOT A REFACTOR.  Measured: swapping 465
# for the table's 452 moves the delivered price **+2.96% at cislunar, +3.29%
# at geo, +3.63% at mars_orbit, +3.65% at mars_surface and +5.21% at
# lunar_surface**.  Those are published numbers downstream, so the swap is a
# release with a re-measurement behind it, not a tidy-up.  Re-measured at
# v0.23.0, after the Mars surface chain lost its terminal burn and most of its
# cost became discarded entry hardware: +0.54% at mars_surface.
#
# What IS derived is the relationship: `_ISP_AT_MOVE` below asserts the table
# still says what this paragraph claims it says, so the discrepancy is
# CHECKED rather than merely written down.  If the row moves, the assertion
# names it and this comment stops being able to go quietly stale.
# The figure is the RL10B-2's ~465.5 s at O/F 5.88 (NASA Glenn, NTRS
# 20200002036, slide 7), rounded: a representative upper-stage proxy, not a
# guarantee for every tug, and deliberately not the fuel table's 452 s
# (General_Research rc-358).
TUG_ISP_S = 465.0
_HYDROLOX = "hydrolox  (LH2 / LOX)"
_ISP_AT_MOVE = 452.0
if _propellant_isp_vac_s(_HYDROLOX) != _ISP_AT_MOVE:
    raise AssertionError(
        "PROPELLANTS_REFERENCE now puts %s at %s s, where delivery.py's "
        "comment is written against %s s.  The chains deliberately fly "
        "TUG_ISP_S = %s (an upper-stage figure, not the datasheet one); "
        "re-read that comment and re-measure before changing either."
        % (_HYDROLOX, _propellant_isp_vac_s(_HYDROLOX), _ISP_AT_MOVE,
           TUG_ISP_S))

# Dry-mass fraction 0.10, stage dry mass / (dry + propellant), is a scenario
# midpoint for a cryogenic upper stage.  ICPS, a modified DCSS, is 3.7 t
# unfueled and 32.7 t fueled, 0.113 (NASA SLS Reference Guide 2022, p. 9); a
# Centaur V figure (~0.08) once quoted here has no primary source found
# (General_Research rc-359).
# No table row: a stage structural fraction is not one of the six tables.
TUG_DRY_MASS_FRAC  = 0.10
# A LANDER is structurally much heavier than a tug for the same propellant
# load: throttleable engines, landing legs, terminal-guidance sensors.
# Apollo 10's LM-4 descent stage: 4,703 lb dry on 18,134 lb of loaded DPS
# propellant, 0.206 (Apollo 10 Press Kit, p. 44).  0.20 is that rounded, a
# lunar lander standing in for every powered descent (General_Research rc-360).
LANDER_DRY_MASS_FRAC = 0.20

# ─── WHAT THE EXPENDED STAGES COST TO BUILD  (v0.4.0) ────────────────────────
# Every burn in a chain throws its stage away, and until v0.4.0 the chain
# charged that stage only for being LAUNCHED: its dry mass rode the LEO $/kg
# and cost nothing to make.  The same mass-without-a-price asymmetry the
# `Propellant tank recurring cost` row was added to close in the consumer.
# Each rate is its row's `value`, for the reason at the top of the file.
#
# Keyed by structural fraction, because that is what a chain leg carries: the
# fraction is what says whether a leg is a tug or a lander.  Asserted distinct,
# since two equal fractions would silently charge a lander as a tug.
if TUG_DRY_MASS_FRAC == LANDER_DRY_MASS_FRAC:
    raise AssertionError("tug and lander dry fractions must differ: they key "
                         "STAGE_HARDWARE_USD_PER_KG")
STAGE_HARDWARE_USD_PER_KG: Dict[float, float] = {
    TUG_DRY_MASS_FRAC:    _ops("Expendable upper stage recurring cost"),
    LANDER_DRY_MASS_FRAC: _ops("Surface lander recurring cost"),
}
# ─── WHAT A MARS ENTRY THROWS AWAY  (v0.23.0) ────────────────────────────────
# The `edl` leg discards everything between atmospheric entry and the landed
# payload: heatshield and backshell with their TPS, parachute, ballast, and
# the powered-descent stage with its propellant.  Until v0.23.0 all of it was
# charged at the TPS row, whose unit is kg of TPS MASS, so the nine tenths of
# it that is not TPS carried a rate for a material it is not made of
# (General_Research rc-982).
#
# Now a kilogram discarded is a mix of three kinds of hardware, in the shares
# NASA's Human Mars EDL Architecture Study gives its two 20 t mid-L/D point
# designs (Dwyer Cianciolo et al. 2020, NTRS 20200002905, Table 5 p. 10),
# counting the entry mass less the 20 t payload as discarded:
#
#                       FR=2.25            FR=1.78            taken
#   entry mass          58,786 kg          54,910 kg
#   total TPS            3,454 kg   8.91%   3,634 kg  10.41%   0.10
#   vehicle structure   12,168 kg  31.37%   8,796 kg  25.20%   0.28
#   everything else     23,164 kg  59.72%  22,480 kg  64.39%   the rest, 0.62
#
# each at the row for its own article:
#
#   TPS              the TPS row, per kg of TPS mass
#   structure        the return-capsule row: structure, TPS frame, parachute
#                    and beacon, the article the downleg already prices an
#                    entry capsule's dry mass at
#   everything else  the expendable-upper-stage row: a whole stage, tanks,
#                    engine and avionics.  Table 5 does not split propellant,
#                    engines and subsystems, and much of this share is
#                    propellant, so the lander row here would bill fuel as
#                    flight hardware.
#
# ⚠️  A HUMAN-SCALE DESIGN STUDY STANDS IN FOR THE FLOWN ROVERS.  No registered
# source splits MSL's or Perseverance's discarded mass by component, so the
# shares are two 20 t designs', rounded.  The blend comes to $49,976 per kg
# discarded against the $50,000 it replaces: the number barely moves, and
# what changed is that each kilogram is now priced as what it is made of.
# Pricing the non-TPS share at the capsule row instead gives $140,000, and the
# rest at the lander row $171,000; the owner chose this split on 2026-12-02.
MARS_EDL_TPS_SHARE = 0.10
MARS_EDL_STRUCTURE_SHARE = 0.28
MARS_EDL_OTHER_SHARE = 1.0 - MARS_EDL_TPS_SHARE - MARS_EDL_STRUCTURE_SHARE
ENTRY_SYSTEM_USD_PER_KG = (
    MARS_EDL_TPS_SHARE * _ops("Heat shield / TPS for Earth return")
    + MARS_EDL_STRUCTURE_SHARE * _ops("Return capsule recurring cost")
    + MARS_EDL_OTHER_SHARE * _ops("Expendable upper stage recurring cost"))
# The TPS row's value, which priced every kg an entry discarded until v0.23.0.
# Passed as `entry_usd_per_kg`, it reproduces every chain priced before then.
ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230 = 50_000.0
# The tug's propellant, at the hydrolox row's reference price.  A couple of
# dollars per kg delivered, and charged anyway: it is consumed.
TUG_PROPELLANT_USD_PER_KG = _propellant_usd_per_kg(_HYDROLOX)
# What that row held before LOX was re-anchored at data contract 1.25.0.  Passed
# as `tug_fuel_usd_per_kg`, it reproduces every chain priced before v0.16.0.
TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160 = 1.5999999999999999
# And what it held before LOX moved again, to DLA's FY2026 price at data
# contract 1.30.0 (General_Research rc-311): reproduces v0.16.0-v0.20.0.
TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210 = 1.7457142857142856

# Fraction of Mars ENTRY mass that survives to be useful payload on the
# surface.  Aeroshell, backshell, parachute and descent stage are all
# discarded.  Measured, not assumed:
#     MSL           entry 3,153 kg  ->  rover   899 kg  = 28.5%
#     Perseverance  entry 3,369 kg  ->  rover 1,026 kg  = 30.5%
# (entry masses are JPL's best-estimated trajectories, Edquist et al. 2022.)
# 0.30 sits at the better of the two and is generous to Mars; larger entry
# vehicles should scale better than MSL's sky-crane, but nothing that size
# has flown.
# ⚠️  IT IS THE WHOLE EDL BOUNDARY, POWERED DESCENT INCLUDED.  Both rovers'
# descent stages flew from backshell separation to touchdown inside it, so
# since v0.23.0 no terminal burn follows it.  Recalibrating it to the mass at
# powered-descent start instead would need a powered-descent-vehicle mass,
# which no registered source gives (General_Research rc-981).
MARS_LANDED_MASS_FRACTION = 0.30


# ─────────────────────────────────────────────────────────────────────────────
# DELIVERY LEG CHAINS
# ─────────────────────────────────────────────────────────────────────────────
# Each destination is a SEQUENCE of legs above LEO, flown by real stages, and
# the mass ratios chain.  Modelling it leg-by-leg rather than as one big Δv
# matters: staging is worth a great deal, and a single-stage lunar lander
# burning 5,920 m/s would come out roughly twice as expensive as the two-stage
# chain that would actually be flown (10.96 against 4.99 kg in LEO per kg
# landed).
#
#   ("burn", Δv m/s, Isp s, dry fraction)  - a propulsive leg
#   ("edl",  surviving mass fraction)      - atmospheric entry, descent, landing
#
# 🚨  `None` AND `[]` ARE DIFFERENT AND THE DIFFERENCE IS LOAD-BEARING.
# `earth_surface` maps to None: there is no chain because the material is
# already at the market and no launch is avoided, so its delivered cost is
# 0 $/kg.  `leo` maps to []: the chain is EMPTY because nothing sits above LEO,
# and its delivered cost is the whole LEO launch price.  A truthiness test
# (`if legs:`) reads them as the same thing and prices LEO at zero.  That is
# not hypothetical — it is exactly the defect economicspace's own
# `worked_calculation.py` shipped and had to fix.  Test `is None`.
DELIVERY_CHAINS: Dict[str, Optional[List[tuple]]] = {
    "earth_surface": None,                       # already at the market
    "leo": [],                                   # nothing above LEO
    # v0.11.0.  A refuelling depot in a standard GTO: 200 km perigee, apogee at
    # GEO, inclined 28.5 deg because that is where Canaveral puts the GEO-bound
    # satellites it would refuel.  One leg, the perigee burn, and it is the
    # first leg of the `geo` chain below, so a GTO kilogram is never dearer
    # than a GEO one.  No plane change: the depot sits in the launch plane.
    "gto": [
        ("burn", _dv("LEO  →  GTO (perigee burn)"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # LEO -> GTO
    ],
    # Two stages, because that is how a GEO delivery is actually flown: an
    # upper stage to GTO, then an apogee burn that circularises AND removes the
    # 28.5 deg parking inclination in one go.  Staging is worth 5.3% here
    # (2.945 kg in LEO per kg against 3.101), which is smaller than the lunar
    # chain's 2x but is the same argument.
    "geo": [
        ("burn", _dv("LEO  →  GTO (perigee burn)"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # LEO -> GTO
        ("burn", _dv("GTO  →  GEO (circularise + plane change)"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # + plane change
    ],
    "cislunar": [
        ("burn", _dv("LEO  →  cislunar NRHO depot"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # TLI + NRHO insertion
    ],
    "lunar_surface": [
        # TLI + LOI, as two rows rather than the table's own "LEO -> lunar
        # surface" 5,920, because that composite is the thing this chain exists
        # to beat: it is the single-stage figure, and staging halves it.
        ("burn", _dv("LEO  →  TLI (trans-lunar injection)")
               + _dv("TLI  →  low lunar orbit (LOI)"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),
        ("burn", _dv("LLO  →  lunar surface (descent)"),
         TUG_ISP_S, LANDER_DRY_MASS_FRAC),                       # powered descent
    ],
    # The 1-sol elliptical staging orbit (250 x 33,793 km).  Capture BINDS the
    # orbit instead of circularising it, so MOI is 900 m/s where a 200-km orbit
    # costs 2,100 at the same arrival energy; the same trade NRHO wins on at the
    # Moon.  Nothing lands, so there is no `edl` leg and no survival fraction.
    "mars_orbit": [
        ("burn", _dv("LEO  →  trans-Mars injection"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # TMI
        ("burn", _dv("Mars arrival  →  1-sol orbit (MOI)"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # 1-sol capture
    ],
    "mars_surface": [
        ("burn", _dv("LEO  →  trans-Mars injection"),
         TUG_ISP_S, TUG_DRY_MASS_FRAC),                          # TMI
        # Entry, parachute, powered descent and touchdown, as ONE boundary:
        # the 0.30 is entry-to-rover, so the descent stage is already in what
        # it discards.  Until v0.23.0 an 800 m/s lander burn followed it and
        # counted the powered descent twice (General_Research rc-981).
        ("edl",  MARS_LANDED_MASS_FRACTION),
    ],
}

# The Δv every chain leg carries, asserted against what this module was moved
# with.  Deriving from a table is only an improvement while the derivation
# still lands on the numbers the consumer's published results were computed
# from; this is the line that says so, and it fails at import rather than at a
# price three steps later.
_CHAIN_DV_AT_MOVE: Dict[str, Tuple[float, ...]] = {
    "earth_surface": (),
    "leo":           (),
    "gto":           (2_455.0,),
    "geo":           (2_455.0, 1_836.0),
    "cislunar":      (3_600.0,),
    "lunar_surface": (4_050.0, 2_050.0),    # descent 1,870 until v0.9.0
    "mars_orbit":    (3_600.0, 900.0),
    "mars_surface":  (3_600.0,),            # (3,600, 800) until v0.23.0
}
for _dest, _expected in _CHAIN_DV_AT_MOVE.items():
    _legs = DELIVERY_CHAINS[_dest]
    _got = tuple(l[1] for l in (_legs or []) if l[0] == "burn")
    if _got != _expected:
        raise AssertionError(
            "DELIVERY_CHAINS[%r] now burns %s where the move recorded %s.  A "
            "delta-v row has moved under it.  That is allowed, but it changes "
            "every in-space price downstream, so update _CHAIN_DV_AT_MOVE "
            "deliberately and tell economicspace." % (_dest, _got, _expected))


# ─────────────────────────────────────────────────────────────────────────────
# DOWNLEG: FROM A DEPOT TO THE TERRESTRIAL MARKET
# ─────────────────────────────────────────────────────────────────────────────
# A commodity with no in-space demand is not worthless at a depot; it is worth
# its Earth price MINUS whatever it costs to fly it the rest of the way down.
# Coming down is far cheaper than going up: you need a heat shield, not a
# launch vehicle, which is why these are a fraction of the figures above.
# 0.10 IS A SCENARIO with no sizing basis: no cargo form, density, geometry or
# included systems is stated, and it excludes the TPS, priced separately.  A
# small sample-return capsule is not a substitute: NASA's Planetary Mission
# Entry Vehicles Quick Reference Guide v4.0 (NTRS 20220010761) gives Hayabusa
# an 18 kg vehicle, a 1.04 kg payload and a 43% TPS mass fraction, another
# mission and payload scope (General_Research rc-598).
DOWNLEG_CAPSULE_DRY_FRAC   = 0.10   # capsule dry mass per kg of cargo
# Mirrors economicspace's Module 4 config dial `heat_shield_frac_of_payload`.
# Typed rather than read, because it is a modelling choice belonging to that
# pipeline and there is no TPS-fraction row in these tables to derive it from.
# One fraction for every destination, at no stated entry speed: LEO, GEO and
# lunar returns differ by several km/s, and shield mass rises with entry speed
# (Dec & Braun 2006).
# 0.15 IS A SCENARIO.  Its denominator is the cargo plus the capsule's dry
# mass, so downleg_cost_usd_per_kg carries 0.15 x 1.10 = 0.165 kg of TPS per
# kg of cargo delivered.  Dec & Braun (AIAA 2006-780, Table 2) give the
# entry-speed sensitivity as thickness, not mass: total PICA 8.324 cm for an
# 11 km/s lunar return against 10.873 cm for a 14 km/s Mars return, 31%
# thicker.  Turning that into a mass fraction needs a shield geometry and
# density, which no row here carries (General_Research rc-739; economicspace's
# own dial is rc-134).
DOWNLEG_TPS_FRAC           = 0.15
DOWNLEG_CAPSULE_USD_PER_KG = _ops("Return capsule recurring cost")
DOWNLEG_TPS_USD_PER_KG     = _ops("Heat shield / TPS for Earth return")
DOWNLEG_RECOVERY_USD       = _ops("Sample recovery operations")
# 10,000 kg is a SCENARIO: the cargo mass one ground recovery is spread
# over, with no recovery-specific basis.  At the $15M recovery point it
# is $1,500/kg; 5,000 kg would make it $3,000 and 20,000 kg $750
# (General_Research rc-740; the per-recovery cost is rc-718).
DOWNLEG_BATCH_KG           = 10_000.0   # nominal batch the recovery is spread over

# 🚨  TYPED, NOT DERIVED, AND THE TABLE BELOW IS WHY.  Four of these seven
# agree with a `DELTA_V_REFERENCE` row exactly and three do not, so a uniform
# lookup would silently move two published prices and fail on a third:
#
#   destination      value    the row                                  agrees?
#   leo                120    (no row: a LEO deorbit burn is not tabulated)
#   gto                 16    (no row: lowering perigee at apogee; v0.11.0)
#   geo              1,490    "GEO -> Earth (deorbit to entry)"  1,488   NO, 2 m/s
#   cislunar           450    "TLI -> NRHO insertion"              450   yes, symmetric
#   lunar_surface    2,700    "Lunar surface -> LLO (ascent)" 1,850 +
#                             ~850 TEI, which has no row (2,720 until v0.9.0,
#                             when the ascent was the descent row, 1,870)
#   mars_orbit         900    "1-sol Mars orbit -> Earth (TEI)"     900   yes
#   mars_surface     6,200    "Mars surface -> low Mars orbit" 4,100 +
#                             "Low Mars orbit -> Earth (TEI)"  2,100     yes, sum
#
# The two that disagree are hand figures that predate the rows; reconciling
# them is a real question and a separate release, because it changes what a
# kilogram of platinum is worth at GEO and in LEO.  Do not fix it here on the
# way past.
#
# The surface cases are punishing, and correctly so: hauling material back UP
# out of a gravity well you just landed in is close to the worst thing you can
# do with it.
# ⚠️  ~850 m/s of trans-Earth injection out of low lunar orbit.  There is no
# row for it: the table has TEI from Mars orbit and from low Mars orbit, and
# nothing for the Moon.  Typed, and the only hand figure in the lunar entry.
# A SCENARIO with no stated LLO altitude or Earth endpoint.  The nearest
# comparator, NASA-CR-186677 (NTRS 19900016723, Table 4B), gives 915 m/s
# TEI plus 60 m/s mid-course from a 200-km lunar orbit to a 400-km Earth
# orbit, entry being a separate phase there: 975 m/s, 125 more than this
# (General_Research rc-741).
_LLO_TEI_DV_M_S = 850.0
# A LEO deorbit burn is likewise untabulated; ~120 m/s lowers perigee out of a
# 200-km circular orbit onto an entry trajectory.
_LEO_DEORBIT_DV_M_S = 120.0
# v0.11.0.  ~16 m/s at GTO apogee lowers perigee from 200 km to an entry
# trajectory at ~50 km: vis-viva at 42,164 km gives 1.5974 km/s on the
# 200 x 35,786 km ellipse and 1.5815 on the 50 km one, 15.9 m/s apart.  Untabulated, like the
# LEO deorbit above.  The entry that follows is at ~10.2 km/s against LEO's
# ~7.8, and the downleg's TPS fraction does not grow with it, which it does not
# for cislunar's ~11 km/s either.
_GTO_DEORBIT_DV_M_S = 16.0
# 🚨  1,490 AND THE TABLE SAYS 1,488.  A hand figure that predates the row and
# is within 0.13% of it.  Reconciling the two is a real question and a
# separate release, because it changes what a kilogram of platinum is worth at
# GEO; it is NOT a rounding to fix on the way past.  Asserted below so the gap
# cannot widen unnoticed.
_GEO_DEORBIT_DV_M_S = 1_490.0
_GEO_DEORBIT_ROW_AT_MOVE = 1_488.0

DOWNLEG_DEPARTURE_DV_M_S: Dict[str, float] = {
    "leo":            _LEO_DEORBIT_DV_M_S,
    "gto":            _GTO_DEORBIT_DV_M_S,
    "geo":            _GEO_DEORBIT_DV_M_S,
    # NRHO departure, symmetric with the insertion burn.
    "cislunar":       _dv("TLI  →  NRHO insertion"),
    # Ascent to LLO, its own row since v0.9.0 (it was the descent row,
    # taken as symmetric, until the descent was re-pinned), plus TEI.
    "lunar_surface":  _dv("Lunar surface  →  LLO (ascent)") + _LLO_TEI_DV_M_S,
    # TEI at periapsis, symmetric with the capture.
    "mars_orbit":     _dv("1-sol Mars orbit  →  Earth (TEI)"),
    # Ascent to low Mars orbit, then TEI from there.
    "mars_surface":   (_dv("Mars surface  →  low Mars orbit")
                       + _dv("Low Mars orbit  →  Earth (TEI)")),
}

# Same contract as `_CHAIN_DV_AT_MOVE`: four of these are lookups now, so a row
# moving under them moves a price, and it should say so rather than just
# happen.  The two hand figures are here too, which is what stops them being
# quietly edited.
_DOWNLEG_DV_AT_MOVE: Dict[str, float] = {
    "leo": 120.0, "gto": 16.0, "geo": 1_490.0, "cislunar": 450.0,
    "lunar_surface": 2_700.0, "mars_orbit": 900.0, "mars_surface": 6_200.0,
}
for _k, _want in _DOWNLEG_DV_AT_MOVE.items():
    if DOWNLEG_DEPARTURE_DV_M_S[_k] != _want:
        raise AssertionError(
            "DOWNLEG_DEPARTURE_DV_M_S[%r] is %s where the move recorded %s.  "
            "A delta-v row has moved under it; that changes what a commodity "
            "with no in-space market is worth at %s."
            % (_k, DOWNLEG_DEPARTURE_DV_M_S[_k], _want, _k))
if _dv("GEO  →  Earth (deorbit to entry)") != _GEO_DEORBIT_ROW_AT_MOVE:
    raise AssertionError(
        "the GEO deorbit row is %s now, not the %s this module's comment "
        "compares its hand figure of %s against.  Re-read that comment."
        % (_dv("GEO  →  Earth (deorbit to entry)"),
           _GEO_DEORBIT_ROW_AT_MOVE, _GEO_DEORBIT_DV_M_S))


# ─────────────────────────────────────────────────────────────────────────────
# THE ARITHMETIC
# ─────────────────────────────────────────────────────────────────────────────

# What the lunar legs burned before v0.9.0 re-pinned the descent to what
# Apollo flew (1,870 -> 2,050 m/s) and gave the ascent its own row (the downleg
# took the descent as symmetric, 2,720 -> 2,700).  Pass these as `burn_dv` /
# `departure_dv_m_s` to reproduce a pre-v0.9.0 price bit for bit; tests pin
# that, because every economicspace Stage 2 table priced before it has to be
# re-derivable.  Every other destination's chain is unchanged.
CHAIN_BURN_DV_BEFORE_V090: Dict[str, Tuple[float, ...]] = {
    "lunar_surface": (4_050.0, 1_870.0),
}
DOWNLEG_DV_BEFORE_V090: Dict[str, float] = {"lunar_surface": 2_720.0}

# What the Mars surface chain flew before v0.23.0: TMI, the 0.30 entry-to-rover
# fraction, then a separate 800 m/s burn on a lander stage (rc-981).  Pass it
# as `legs`, with `entry_usd_per_kg=ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230`, to
# reproduce a pre-v0.23.0 Mars surface price bit for bit.  Typed, like the
# v0.9.0 figures: no chain reads the 800 m/s row any more.
DELIVERY_CHAINS_BEFORE_V0230: Dict[str, List[tuple]] = {
    "mars_surface": [
        ("burn", 3_600.0, TUG_ISP_S, TUG_DRY_MASS_FRAC),
        ("edl",  MARS_LANDED_MASS_FRACTION),
        ("burn", 800.0, TUG_ISP_S, LANDER_DRY_MASS_FRAC),
    ],
}


def _chain(destination: str, burn_dv=None, legs=None):
    """The chain for `destination`, with each burn's Δv replaced from
    `burn_dv` (in chain order) when one is given.  None leaves it as is.
    `legs` replaces the whole chain (see `DELIVERY_CHAINS_BEFORE_V0230`)."""
    if legs is None:
        legs = DELIVERY_CHAINS.get(str(destination or "").strip().lower())
    if legs is None or burn_dv is None:
        return legs
    burns = [i for i, l in enumerate(legs) if l[0] == "burn"]
    if len(burn_dv) != len(burns):
        raise ValueError("burn_dv gives %d values for %r, whose chain has %d "
                         "burns" % (len(burn_dv), destination, len(burns)))
    legs = list(legs)
    for i, dv in zip(burns, burn_dv):
        _, _, isp, dry = legs[i]
        legs[i] = ("burn", float(dv), isp, dry)
    return legs


def stage_mass_ratio(dv_m_s: float, isp_s: float, dry_mass_frac: float) -> float:
    """Initial mass needed per kg of payload for one propulsive leg.

        R  = exp(Δv / (Isp·g0))                        rocket equation
        p  = (R − 1)(1 + d)                            propellant per kg payload
        δ  = d / (d + p)   ⇒   d = δ(R−1) / (1 − δR)   stage dry mass
        m0 = R (1 + d)                                 total mass to start with

    Returns inf when δ·R ≥ 1; the tank cannot close on that Δv and no amount
    of propellant will fix it.  That is the same condition `propellants.py`
    hits on its own tankage term, and it is a feasibility statement rather than
    an expensive answer.
    """
    if dv_m_s <= 0:
        return 1.0
    r = math.exp(float(dv_m_s) / (isp_s * G0_M_S2))
    if dry_mass_frac * r >= 1.0:
        return float("inf")
    d = dry_mass_frac * (r - 1.0) / (1.0 - dry_mass_frac * r)
    return r * (1.0 + d)


def delivery_mass_ratio(destination: str, burn_dv=None, legs=None) -> float:
    """Kilograms that must reach LEO per kilogram delivered to `destination`.

    Walk the chain BACKWARDS from the payload, multiplying up the mass each leg
    demands.  An `edl` leg divides rather than multiplies: surviving 30% of
    entry mass means you must arrive with 1/0.30 = 3.33 kg for every kg that
    lands.

    1.0 at `leo`, which has an empty chain; 0.0 at `earth_surface`, which has
    no chain at all.  `inf` where a tank cannot close.  `burn_dv` replaces each
    burn's Δv, in chain order (see `CHAIN_BURN_DV_BEFORE_V090`); `legs`
    replaces the chain (see `DELIVERY_CHAINS_BEFORE_V0230`).
    """
    legs = _chain(destination, burn_dv, legs)
    if legs is None:
        return 0.0                       # earth_surface avoids no launch at all

    mass = 1.0                           # kg that must exist at the start of the chain
    for leg in reversed(legs):
        if leg[0] == "edl":
            frac = float(leg[1])
            mass = mass / frac if frac > 0 else float("inf")
        else:
            _, dv, isp, dry = leg
            mass *= stage_mass_ratio(dv, isp, dry)
        if not math.isfinite(mass):
            return float("inf")
    return mass


def delivery_hardware_usd_per_kg(destination: str, burn_dv=None,
                                 tug_fuel_usd_per_kg: Optional[float] = None,
                                 legs=None,
                                 entry_usd_per_kg: Optional[float] = None) -> float:
    """What building the expended stages costs, per kg delivered.  (v0.4.0.)

    Walks the chain backwards exactly as `delivery_mass_ratio` does, and at
    each leg charges what that leg throws away:

        burn   stage dry mass x its STAGE_HARDWARE_USD_PER_KG rate
               + propellant mass x TUG_PROPELLANT_USD_PER_KG
        edl    the mass the entry discards x ENTRY_SYSTEM_USD_PER_KG

    each scaled by the mass that leg carries.  0.0 at `leo` and
    `earth_surface`, where nothing is expended above LEO; `inf` where a tank
    cannot close.  `burn_dv` and `legs` as for `delivery_mass_ratio`;
    `tug_fuel_usd_per_kg` replaces the fuel price and `entry_usd_per_kg` the
    rate per kg an entry discards.
    """
    legs = _chain(destination, burn_dv, legs)
    if not legs:
        return 0.0

    fuel = (TUG_PROPELLANT_USD_PER_KG if tug_fuel_usd_per_kg is None
            else float(tug_fuel_usd_per_kg))
    entry_rate = (ENTRY_SYSTEM_USD_PER_KG if entry_usd_per_kg is None
                  else float(entry_usd_per_kg))
    mass, cost = 1.0, 0.0
    for leg in reversed(legs):
        if leg[0] == "edl":
            frac = float(leg[1])
            if frac <= 0:
                return float("inf")
            entry = mass / frac
            cost += (entry - mass) * entry_rate
            mass = entry
        else:
            _, dv, isp, dry = leg
            m0 = stage_mass_ratio(dv, isp, dry)
            if not math.isfinite(m0):
                return float("inf")
            # m0 = R(1 + d): the stage dry mass and propellant fall out of it.
            r = math.exp(float(dv) / (isp * G0_M_S2))
            stage_dry = m0 / r - 1.0
            propellant = m0 - 1.0 - stage_dry
            cost += mass * (stage_dry * STAGE_HARDWARE_USD_PER_KG[dry]
                            + propellant * fuel)
            mass *= m0
    return cost


def delivered_cost_usd_per_kg(
    destination:    str,
    leo_usd_per_kg: float = LEO_LAUNCH_USD_PER_KG,
    stage_hardware: bool = True,
    burn_dv=None,
    tug_fuel_usd_per_kg: Optional[float] = None,
    legs=None,
    entry_usd_per_kg: Optional[float] = None,
) -> float:
    """Cost of putting 1 kg of payload at `destination`, launched from Earth.

    This is the "launch cost avoided" that gives material already in space its
    value.  Derived, not tabulated: the leg chain's mass ratio charged at the
    LEO launch price, plus (v0.4.0) what the stages the chain expends cost to
    build.

    `stage_hardware=False` with `leo_usd_per_kg=4253.0` reproduces every
    pre-v0.4.0 figure bit for bit, which is how a result measured before this
    release is re-derived rather than re-guessed.  `leo_usd_per_kg=2414.0`
    reproduces v0.4.0-v0.7.0, and adding
    `burn_dv=CHAIN_BURN_DV_BEFORE_V090["lunar_surface"]` reproduces a lunar
    price from before v0.9.0's descent re-pin.
    `tug_fuel_usd_per_kg=TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160` reproduces the
    v0.4.0-v0.15.0 fuel line, and `TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210` the
    v0.16.0-v0.20.0 one.  A Mars surface price from before v0.23.0 also
    needs `legs=DELIVERY_CHAINS_BEFORE_V0230["mars_surface"]` and
    `entry_usd_per_kg=ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230`.

    Unknown destinations return 0.0 rather than raising, which is the
    behaviour its consumer has always had: a destination with no chain avoids
    no launch.
    """
    mass = delivery_mass_ratio(destination, burn_dv, legs)
    if not math.isfinite(mass):
        return float("inf")
    cost = float(leo_usd_per_kg) * mass
    if stage_hardware:
        cost += delivery_hardware_usd_per_kg(destination, burn_dv,
                                             tug_fuel_usd_per_kg, legs,
                                             entry_usd_per_kg)
    return cost


def downleg_cost_usd_per_kg(destination: str,
                            departure_dv_m_s: Optional[float] = None,
                            recovery_in_mass_ratio: bool = False) -> float:
    """Cost of moving 1 kg from an in-space depot to the terrestrial market.

    Capsule + TPS, scaled by the mass ratio of the departure burn because that
    propellant is extra mass that has to be built and flown, plus a share of
    the recovery campaign, which is not.  A recovery is a charge per batch on
    the ground: one batch is one recovery however hard it was to send home.

    Returns 0.0 for `earth_surface` and for anything unrecognised; the material
    is already there.  `departure_dv_m_s` replaces the departure burn
    (`DOWNLEG_DV_BEFORE_V090` reproduces a pre-v0.9.0 lunar downleg), and
    `recovery_in_mass_ratio=True` reproduces the pre-v0.16.0 charge, which
    multiplied the recovery by the mass ratio as well.
    """
    key = str(destination or "").strip().lower()
    if key not in DOWNLEG_DEPARTURE_DV_M_S:
        return 0.0
    capsule_kg = DOWNLEG_CAPSULE_DRY_FRAC
    tps_kg     = DOWNLEG_TPS_FRAC * (1.0 + capsule_kg)
    hardware   = (capsule_kg * DOWNLEG_CAPSULE_USD_PER_KG
                  + tps_kg * DOWNLEG_TPS_USD_PER_KG)
    recovery   = DOWNLEG_RECOVERY_USD / DOWNLEG_BATCH_KG
    # Departure burn shows up as extra mass to be built and flown.
    dv = (DOWNLEG_DEPARTURE_DV_M_S[key] if departure_dv_m_s is None
          else float(departure_dv_m_s))
    r = math.exp(dv / (TUG_ISP_S * G0_M_S2))
    if recovery_in_mass_ratio:
        return (hardware + recovery) * r
    return hardware * r + recovery


say("OK  Delivery chains loaded - %d destinations, %d with a downleg"
    % (len(DELIVERY_CHAINS), len(DOWNLEG_DEPARTURE_DV_M_S)))
