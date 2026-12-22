# -*- coding: utf-8 -*-
"""Storage systems reference table: 20 systems across the storage domains.

Extracted verbatim from economicspace modules/transportation.py, pipeline_version 1.14.0,
commit b0b18b2de301653ee23de1bd3779867ae5b617a1 (2026-09-04).
"""

from typing import List

from ._log import say
from .operations import OPERATIONAL_COSTS_REFERENCE
from .propellants import _COPV_PERFORMANCE_J_PER_KG, _TANK_BASE_KG_PER_L

# ─────────────────────────────────────────────────────────────────────────────
# STORAGE SYSTEMS REFERENCE TABLE  (v1.9.0)
# ─────────────────────────────────────────────────────────────────────────────
# Storage was the largest unmodelled block in this pipeline.  Before v1.9.0 the
# entire treatment of it was one column, `boiloff_pct_per_day`, and a
# `density_kg_per_L` that was computed, exported, and read by nothing.  Four
# distinct things were missing, and they fail in different ways:
#
#   propellant  Tank mass scales with VOLUME, so leaving it out subsidises
#               every low-density propellant.  Now derived per propellant in
#               PROPELLANTS_REFERENCE; the rows here are the shared constants
#               that derivation rests on, plus the active-cooling option, which
#               is the only way to trade mass and power against boil-off.
#   cargo       The mined mass has to be HELD.  Ore needs restraint against the
#               return burn; volatiles need to still be there after four years
#               of cruise.  This pipeline sells water at an in-space depot and
#               has never once asked what keeps it from subliming on the way.
#   energy      A rotating body spends roughly half its time in the dark and
#               the mining rig does not stop.  Storage, not generation, is what
#               sets the power system's mass in that regime, and past ~3 AU
#               photovoltaics stop being the answer at all.
#   depot       Propellant left in orbit for someone else to collect.  The
#               entry that makes Starship's escape payload mean anything.
#
# Rows are reference data.  What Module 4 consumes has a matching entry in
# OPERATIONAL_COSTS_REFERENCE, because that is the table `_ops_value()` reads;
# this table is the taxonomy and the citations behind those numbers.

_REF_YEAR_STORAGE = 2026


# ─── FIGURES THIS TABLE MIRRORS FROM OPERATIONAL_COSTS  (v1.15.0) ────────────
# The comment above already says the rule: "What Module 4 consumes has a
# matching entry in OPERATIONAL_COSTS_REFERENCE", because that is the table
# Stage 4 reads, and `load_storage` repeats it -- add a figure here that Stage 4
# needs and you must add it there too.
#
# ⚠️  THREE FIGURES WERE OBEYING THAT RULE BY BEING TYPED TWICE.  RTG specific
# power, the eclipse fraction and the volatile containment mass each existed as
# a literal value AND a literal range in both files, agreeing only because
# nobody had edited one of them yet.  CITATIONS.md states the principle this
# breaks at the top of the file: two copies of one measurement is a defect
# waiting to happen, because one of them gets updated.
#
# So the copy in THIS file is now read from the other one.  Direction matters:
# `operational_costs` is what Stage 4 consumes and this table is the taxonomy
# and the citations behind it, so ops is the authority and storage mirrors.
#
# Renaming the ops category raises a KeyError at import rather than silently
# unlinking the two, which is the whole point of doing it by lookup instead of
# by comment.
_OPS_BY_CATEGORY = {r["category"]: r for r in OPERATIONAL_COSTS_REFERENCE}


def _mirrors_ops(category: str):
    """`(value, range_low, range_high)` for a figure OPERATIONAL_COSTS states.

    ⚠️  The two tables word their `unit` strings differently on purpose -- "W
    electric per kg" against "Watts-electric per kg of RTG" -- and that is
    presentation, not data.  Only the NUMBERS are shared, and only the numbers
    are mirrored here.
    """
    row = _OPS_BY_CATEGORY[category]
    return row["value"], row["range_low"], row["range_high"]


# Unpacked at module level rather than called inline, so the three rows below
# stay readable as a table and the link is visible in one place.
_RTG_W_PER_KG    = _mirrors_ops("RTG specific power")
_ECLIPSE_FRAC    = _mirrors_ops("Eclipse / night-side dark fraction")
_VOLATILE_HOLDUP = _mirrors_ops("Volatile cargo containment")

STORAGE_REFERENCE: List[dict] = [
    # ── PROPELLANT STORAGE ───────────────────────────────────────────────────
    {
        "name":            "Low-pressure liquid propellant tank",
        "domain":          "propellant",
        "unit":            "kg of tank per litre of propellant",
        "value":           _TANK_BASE_KG_PER_L,
        "range_low":       0.013,
        "range_high":      0.035,
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "The base figure every non-pressurised storage class in "
                 "PROPELLANTS_REFERENCE multiplies.  Bracketed by three flight "
                 "articles: Shuttle ET 0.0129 kg/L (big dumb tank, cheap per "
                 "litre), Falcon 9 stage 2 ~0.033, Centaur III ~0.035 (the last "
                 "two include thrust structure and avionics mounts).  Derivation "
                 "and the ∝V-vs-∝V^⅔ caveat are at _TANK_BASE_KG_PER_L.  SCENARIO base: 0.025 kg/L is a judgement between three articles whose numerators are inert or structural mass (thrust structure and avionics mounts included for the upper stages), not tank shells.  Only the Shuttle anchor is sourced: the SLWT's 26,535 kg inert weight over its 553,963 + 1,515,461 L LOX and LH2 tanks is 0.01282 kg/L (NASA SP-2009-4012, Table 2-86), 0.6% below the 0.0129 used.  The Falcon 9 and Centaur III figures have no recorded source (General_Research rc-585).",
    },
    {
        "name":            "COPV burst performance factor",
        "domain":          "propellant",
        "unit":            "J per kg (PV/W)",
        "value":           _COPV_PERFORMANCE_J_PER_KG,
        "range_low":       250_000,
        "range_high":      600_000,
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "~40 km × g0.  Sets tank mass for every supercritical-gas "
                 "propellant but xenon: m/V = 1.5·p_operating/(PV/W).  By it "
                 "xenon at 10 MPa would pay 2.05% of its mass in tankage and "
                 "krypton at 18 MPa pays 7.9%; xenon's rows carry Dawn's flown "
                 "5.1% since data contract 1.32.0 — the cheaper propellant needs the heavier "
                 "bottle, and the trade did not exist in this model before.\n"
                 "Comparator: six cryogenic NASA test articles on two liner "
                 "configurations burst at P_b·V/W of 326.5-416.6 kJ/kg (NTRS "
                 "20080009730, Tables 1-3), bracketing this value, for small "
                 "1.8 ft3 helium-pressurant vessels with minimum burst at 1.5x "
                 "MOP; the range here stays an estimate for other sizes and "
                 "materials (General_Research rc-417).  NASA's other COPV "
                 "reports (Greene et al., NTRS 20100021151; Kezirian, Johnson "
                 "& Phoenix, NTRS 20110015972; Parker & Prosser, "
                 "NASA/TM-20260002192) cover stress rupture and flight "
                 "rationale, not a performance factor.",
    },
    {
        "name":            "Multi-layer insulation (passive)",
        "domain":          "propellant",
        "unit":            "kg per m² of tank surface",
        "value":           1.2,
        "range_low":       0.5,
        "range_high":      3.0,
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "60-layer aluminised-Mylar blanket, the passive baseline behind "
                 "every boiloff_pct_per_day figure in the propellant table. "
                 "Carried inside the storage-class tank multipliers rather than "
                 "as a separate area term, because this pipeline never computes "
                 "a tank's surface area — only its volume.\n"
                 "ESTIMATE: neither the 60 layers nor the 1.2 kg/m² has a "
                 "source.  NASA's boil-off reduction tests (Plachta, Johnson & "
                 "Feller, NTRS 20150000134) used 30-layer, 18-layer and "
                 "75-layer blankets and give no areal density.  Comparator: NASA KSC cryogenic MLI tests measured 2.98 kg/m2 for a 60-layer blanket and 2.41 for a 40-layer one (Johnson, NTRS 20110014002, Table 3), test coupons with seams.  The 1.2 and its 0.5-3.0 band stay a SCENARIO, with no blanket construction or areal-mass boundary stated; the measured 60-layer figure sits at the band's top (General_Research rc-320).",
    },
    {
        "name":            "Zero-boil-off cryocooler (20 K)",
        "domain":          "propellant",
        "unit":            "W electrical input per W lifted at 20 K",
        "value":           80.0,
        "range_low":       50.0,
        "range_high":      150.0,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Reverse-turbo-Brayton.  NASA's 20 W / 20 K unit measured "
                 "91.6 W/W at its 285 K-reject test point, 14.5% of Carnot "
                 "(best point 15.6%), against a programme threshold of 80 W/W, "
                 "which is this row, and a goal of 60 (Nugent, Grotenrath & "
                 "Johnson 2022, NTRS 20220009350, Tables 1 and 3).  The "
                 "Gifford-McMahon cooler on the MHTB zero-boil-off test needed "
                 "350 W/W, 4% of Carnot (Hastings et al., NASA/TP-2010-216453).  "
                 "Carnot at 20 K against a 300 K reject is 14 W/W.  Until "
                 "0.12.5 this note said real machines run 15-25% of Carnot, "
                 "which no source gives, above the best tested point, and "
                 "which gives 56-93 W/W rather than the 50-150 band.  The band "
                 "is an estimate.  NASA's ZBO and eCryo programmes have run 20 K "
                 "coolers on the ground; nothing has flown on a propellant tank.\n"
                 "This is the row that turns boil-off from a fact into a CHOICE: "
                 "spend array mass and power, keep the hydrogen.  Module 4 does "
                 "not offer that choice yet — it applies boiloff_pct_per_day "
                 "passively — so hydrolox is charged the full 0.05%/day with no "
                 "option to buy it down.  That is conservative for hydrolox and "
                 "it is a known gap, not a modelling decision.  80 W/W is the RTB cryocooler programme threshold near 20 W of lift at 20 K (Nugent, Grotenrath & Johnson, NTRS 20220009350, Table 1), tested at 91.6 W/W with 19.21 W lift and 285 K rejection (Table 3).  The 50 and 150 W/W ends have no source, and specific power climbs at lower lift (156.9 W/W at 7.02 W, 247.2 W/W at 2.99 W), so the band is a scenario for a ~20 W design point (General_Research rc-701).",
    },
    {
        "name":            "Cryocooler specific mass (20 K)",
        "domain":          "propellant",
        "unit":            "kg per W lifted at 20 K",
        "value":           5.0,
        "range_low":       2.0,
        "range_high":      15.0,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Cold head, compressor, recuperator and radiator.  Pairs with "
                 "the row above: a tank leaking 20 W needs ~100 kg of machine "
                 "and ~1.6 kW of electrical power to hold it at zero boil-off, "
                 "and the array for that 1.6 kW is another ~27 kg at 1 AU and "
                 "~240 kg at 3 AU.  Which is why zero-boil-off is a near-Sun "
                 "answer and passive tolerance is the far one.\n"
                 "Source: NASA's 20 W / 20 K reverse-turbo-Brayton cooler is "
                 "5.5 kg/W on its flight-like mass projection (106.3 kg, "
                 "against 336.9 kg as tested), against a project goal of 4.4 "
                 "and a previous state of the art of 18.7 kg/W at 1 W of lift "
                 "(Nugent, Grotenrath & Johnson 2022, NTRS 20220009350, Table "
                 "1).  5.0 sits between test and goal, and the worked example "
                 "matches the test: 19.2 W lifted on 1.76 kW of input.  The "
                 "2.0-15.0 kg/W band is a scenario: the same report's "
                 "flight-like acceptance points run 4.7 to 35.5 kg/W (Table "
                 "3), which neither reach 2.0 nor define the band "
                 "(General_Research rc-812).",
    },
    {
        "name":            "Vapour-cooled shield",
        "domain":          "propellant",
        "unit":            "fraction of passive boil-off removed",
        "value":           0.40,
        "range_low":       0.25,
        "range_high":      0.60,
        "status":          "operational",
        "trl":             8,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Route the boil-off gas through a shield on its way overboard "
                 "and it intercepts heat that would have boiled more.  Free in "
                 "power, cheap in mass, and it only works while something is "
                 "already boiling.  Flown on ground and airborne cryogenic "
                 "systems; the 0.05%/day hydrolox figure already assumes a "
                 "good passive stack including this.  SCENARIO: no test gives 0.40 [0.25, 0.60].  NASA's SHIIVER tests on a 4 m tank found under 3% less boil-off at 50% fill without dome MLI and essentially none with it (NTRS 20205008233, Table 46), and NASA's 2018 roadmap put vapour cooling at TRL 5 (NTRS 20190000305, p. 5): TRL 8 rests on ground and airborne use, not flight in this role (General_Research rc-489).",
    },

    # ── CARGO / ORE CONTAINMENT ──────────────────────────────────────────────
    {
        "name":            "Bulk ore restraint (bag / hopper)",
        "domain":          "cargo",
        "unit":            "kg of containment per kg of ore",
        "value":           0.15,
        "range_low":       0.08,
        "range_high":      0.30,
        "status":          "development",
        "trl":             4,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Tankage, primary structure and cargo restraint for loose "
                 "regolith.  This is the number Module 4 carries as "
                 "`return_structure_frac_of_payload`, recorded here so the "
                 "cargo side of storage has a citation of its own.  ENGINEERING "
                 "ESTIMATE: NASA OIG IG-18-016 gives cargo capacities but no dry "
                 "masses, so no registered source sets this ratio.  0.15 is "
                 "aggressive and assumes dense ore in a body-mounted hopper "
                 "rather than a pressurised hold.  Before v1.10.0 it was zero "
                 "and the cascade happily loaded 125 t of ore into a 500 kg can.  The [0.08, 0.30] band is a scenario too: across it Module 4 carries 0.22 kg more dry return mass per kg of payload, before the rocket-equation cascade.  Motiwala et al.'s 0.038-0.45 structural fractions (NASA/TM-2014-218366) are stage-level and Cygnus figures are PCM-only, so neither sets a loose-regolith hopper ratio (General_Research rc-821).",
    },
    {
        "name":            "Volatile cargo containment (water ice)",
        "domain":          "cargo",
        "unit":            "kg of containment per kg of volatile cargo",
        # Mirrored from OPERATIONAL_COSTS "Volatile cargo containment".
        "value":           _VOLATILE_HOLDUP[0],
        "range_low":       _VOLATILE_HOLDUP[1],
        "range_high":      _VOLATILE_HOLDUP[2],
        "status":          "development",
        "trl":             4,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Water sold at a depot has to still be water on arrival.  In "
                 "vacuum at 1 AU, exposed ice in sunlight sits well above its "
                 "sublimation threshold and is simply gone; shaded and blanketed "
                 "it is stable for decades.  So the cost is a sealed, shaded "
                 "hold — heavier than an ore hopper, far lighter than a cryogen "
                 "tank, and no active power.  ENGINEERING ESTIMATE: no "
                 "published source gives the mass fraction or the hold's "
                 "stability over cruise; see the OPERATIONAL_COSTS twin.\n"
                 "✅  MODELLED as of Module 4 v1.14.0, through the "
                 "'Volatile cargo containment' OPERATIONAL_COSTS row — this "
                 "table is not one Module 4 loads, which is why the figure sat "
                 "here unread for two releases while the pipeline priced water "
                 "at every in-space destination and charged nothing to keep it "
                 "through a four-year cruise.  It was not a rounding term: the "
                 "best cislunar missions run ~88% water by mass, so the "
                 "commodity carrying the result was the one flying free.",
    },
    {
        "name":            "Sintered / consolidated cargo",
        "domain":          "cargo",
        "unit":            "Wh per kg of ore consolidated",
        "value":           350,
        "range_low":       150,
        "range_high":      800,
        "status":          "concept",
        "trl":             3,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Melt or sinter the concentrate into billets and the restraint "
                 "problem mostly goes away — a solid block needs mounts, not a "
                 "hopper, and it cannot migrate under thrust or leak dust into "
                 "mechanisms.  Trades containment mass for processing energy at "
                 "a body where power is the binding constraint.  Studied for "
                 "lunar regolith (microwave sintering); not demonstrated on "
                 "asteroid material.  SCENARIO: no calculation or test gives 350 [150, 800] Wh/kg.  NASA's vacuum-sintering (NTRS 20230008596) and microwave-sintering (NTRS 20205010871) work on lunar simulant reports no energy per kg (General_Research rc-492).",
    },
    {
        "name":            "Dust mitigation and seals",
        "domain":          "cargo",
        "unit":            "kg per kg of mining hardware",
        "value":           0.08,
        "range_low":       0.03,
        "range_high":      0.20,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Regolith fines degrade seals and mechanisms: Apollo 12's "
                 "suit leak rates rose from 0.15 to 0.25 psi/min over its EVAs "
                 "(Gaier, p. 6).  InSight's mole stalled "
                 "for another reason, too little soil friction against the "
                 "hammer's recoil and high penetration resistance (Spohn et al., "
                 "sec. 6).  In microgravity ejecta stays aloft longer: "
                 "Hayabusa2's impact images run from 4 to 497 s after impact, "
                 "and re-impact and deposition after that are modelled (Kikuchi "
                 "et al.).  Until data contract 1.31.0 this note said fines "
                 "ended Apollo's EVAs early, jammed the mole and persisted for "
                 "hours (General_Research rc-990).  Labyrinth seals, "
                 "electrodynamic screens and bellows on every joint; on Blue "
                 "Ghost an electrodynamic screen cleared 97% of dust from a "
                 "glass coupon and 82% from a radiator coupon (NASA, p. 2, Fig. "
                 "4), and VIPER's publications describe a mobility-seal design.  "
                 "The 0.08 kg/kg and its 0.03-0.20 band are mass SCENARIOS with "
                 "no bill of materials.  Folded into the mining-rig recurring "
                 "rate in this pipeline rather than charged separately: nothing "
                 "is priced on this fraction; listed so it is visible "
                 "(General_Research rc-991).",
    },

    # ── ONBOARD ENERGY STORAGE ───────────────────────────────────────────────
    {
        "name":            "Li-ion battery (system level)",
        "domain":          "energy",
        "unit":            "Wh per kg",
        "value":           130,
        "range_low":       90,
        "range_high":      200,
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Cells reach 250-300 Wh/kg (NASA ~265 Wh/kg: Ali et al., "
                 "Frontiers in Energy Research, 2023); packaging, harness, cell "
                 "balancing and thermal roughly halve it at the system level.  "
                 "130 Wh/kg is an engineering analogy: five protected NASA "
                 "Li-ion packs for the D-RATS spacesuit simulators measured "
                 "124-133 Wh/kg, mean 129.6 (Bennett & Baldwin 2010, "
                 "NASA/TM-2010-216906, Table 5), packs rather than spacecraft "
                 "batteries (General_Research rc-342).  NASA's Li-ion state of "
                 "the art is 175 Wh/kg (Schmitz et al., IEEE Aerospace 2023, "
                 "NTRS 20230001487, Table 3).  Already "
                 "inside the 60 W/kg 'Power system specific mass' row rather "
                 "than added to it — that row is explicitly PV + PMAD + battery "
                 "+ structure, which is why it is 60 W/kg against ROSA's ~150 "
                 "W/kg at the wing.",
    },
    {
        "name":            "Regenerative fuel cell",
        "domain":          "energy",
        "unit":            "Wh per kg",
        "value":           400,
        "range_low":       250,
        "range_high":      700,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Electrolyse water in the light, run it back through a fuel "
                 "cell in the dark.  Several times a battery's energy density "
                 "(NASA's 1 kW lunar-polar case: 400 Wh/kg against Li-ion's "
                 "160) and it gets "
                 "better the longer the dark period, because tank mass and "
                 "converter mass are separate — which is the opposite of a "
                 "battery.  For a mining rig on a rotating body it is the "
                 "obvious architecture, and it stores the one consumable the "
                 "asteroid itself supplies.  Studied by NASA for lunar night "
                 "survival; not flown.\n"
                 "What the density leaves out: NASA's 100 W demonstration "
                 "measured 47.4% round trip for the stacks alone, before "
                 "balance-of-plant power (Bennett, Smith & Jakupca, "
                 "NASA/TM-20205000357, Table III), against 0.90 for the "
                 "battery.  At a dark fraction of 0.5 the array oversize "
                 "[(1−f) + f/η]/(1−f) is 2.11× with a battery and 3.11× at "
                 "0.474, so part of the storage mass saved is paid back in "
                 "array.  The 400 Wh/kg is one NASA design case: 1 kW for a "
                 "120 h lunar-polar night, 300 kg (Csank, Electric Power on the "
                 "Lunar Surface, NTRS 20240013588, slide 12).  NASA puts RFC "
                 "systems at ~100-600 Wh/kg with power and duration, 550 for a "
                 "350 h equatorial night and 200 for a 13 h Mars one, so the "
                 "value and its range are mission-dependent estimates, not an "
                 "asteroid figure (General_Research rc-414).",
    },
    {
        "name":            "Flywheel energy storage",
        "domain":          "energy",
        "unit":            "Wh per kg",
        "value":           100,
        "range_low":       40,
        "range_high":      180,
        "status":          "development",
        "trl":             6,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Unlimited cycle life and it doubles as a momentum wheel, which "
                 "a rotating-body operation needs anyway.  NASA G2 flywheel ran "
                 "on the ground at 60,000 rpm; the ISS flight unit was cancelled. "
                 "Energy density is no better than lithium, so it only wins where "
                 "cycle count or attitude control dominates.\n"
                 "ESTIMATE: the 100 Wh/kg has no source.  The G2 report "
                 "(Jansen & Dever, NASA/CR-2006-213862) describes a 525 W-hr, "
                 "1 kW module built for a laboratory, where weight was not a "
                 "significant factor, and gives no Wh/kg.  Comparator: NASA's G2 gives 5.3 Wh/kg usable at the module and 23.1 Wh/kg for the rotor alone, a lab demonstrator where weight did not matter; 100 and its range stay estimates without a defined mass boundary (General_Research rc-416).",
    },
    {
        "name":            "Eclipse / night-side power fraction",
        "domain":          "energy",
        "unit":            "fraction of mission time without sunlight",
        # Mirrored from OPERATIONAL_COSTS "Eclipse / night-side dark fraction".
        "value":           _ECLIPSE_FRAC[0],
        "range_low":       _ECLIPSE_FRAC[1],
        "range_high":      _ECLIPSE_FRAC[2],
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "A rig anchored to a rotating body is in shadow about half the "
                 "time — typical asteroid rotation periods run 2-20 h, so the "
                 "dark period is hours, not the 35 minutes of a LEO eclipse. "
                 "Sizing storage for it roughly DOUBLES the power system for a "
                 "given continuous draw.  Vesta comparator: the solar disk is \"typically seen about half the time in the tropics\", while annual mean visibility runs 0.363-0.566 across the body with latitude, tilt, shape and topography (Stubbs & Wang 2012, Icarus 217, p. 275).  0.50 is a scenario geometry, not a generic asteroid fraction, and no source sets the range (General_Research rc-413).\n"
                 "✅  MODELLED as of Module 4 v1.14.0, through the "
                 "'Eclipse / night-side dark fraction', 'Energy storage usable "
                 "specific energy' and 'Power-system row baseline dark period' "
                 "OPERATIONAL_COSTS rows.  Module 4 now installs "
                 "[(1−f) + f/η]/(1−f) = 2.11× the continuous draw and adds the "
                 "storage the body's OWN rotation period demands, less what the "
                 "60 W/kg row already carries.  Radioisotope plants are exempt "
                 "and the EP array is exempt — one is flat with time, the other "
                 "is in permanent sunlight.",
    },
    {
        "name":            "RTG specific power",
        "domain":          "energy",
        "unit":            "W-electric per kg",
        # Mirrored from OPERATIONAL_COSTS "RTG specific power".
        "value":           _RTG_W_PER_KG[0],
        "range_low":       _RTG_W_PER_KG[1],
        "range_high":      _RTG_W_PER_KG[2],
        "status":          "operational",
        "trl":             9,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "GPHS-RTG: 290 We at 56 kg = 5.2 W/kg (Cassini, New Horizons). "
                 "MMRTG: 110 We at 44 kg = 2.5 W/kg (Curiosity, Perseverance) — "
                 "worse, because it is designed to work in an atmosphere too. "
                 "Flat with heliocentric distance, which is the entire point: "
                 "at 1 AU the 60 W/kg solar row beats it twelve times over, at "
                 "3 AU solar falls to 6.7 W/kg and they cross, and past ~3.2 AU "
                 "nuclear wins outright.  The pipeline's catalog runs well past "
                 "3 AU.",
    },
    {
        "name":            "Fission surface power (Kilopower class)",
        "domain":          "energy",
        "unit":            "W-electric per kg",
        "value":           6.7,
        "range_low":       0.7,
        "range_high":      15.0,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "KRUSTY (2018) was a ground nuclear test of a 5 kW(thermal) "
                 "prototype for a 1 kW(electric)-class Kilopower system, on "
                 "HEU U-7.65Mo fuel.  Electrical conversion was shown only in "
                 "part, by two Stirling converters with dummy heat rejection "
                 "for the rest (Poston et al., KRUSTY Reactor Design, Nuclear "
                 "Technology 206, 2020; McClure et al., same issue), so it "
                 "demonstrated the reactor, not a 1 kWe power system.  It was "
                 "the first new US space reactor test in decades.  A 10 kWe "
                 "unit is a design estimate, not a flown one: 1,544 kg "
                 "preliminary (Gibson, Mason & Bowman 2015, NASA/TM-2015-218460, "
                 "Table I; General_Research rc-349), ~1,500 kg rounded, so 6.7 "
                 "W/kg, and unlike an RTG it scales: the "
                 "reactor mass is dominated by shielding and radiator, not by "
                 "fuel.  The only power source in this table that could run a "
                 "hundred-kilowatt beneficiation plant at 3 AU.",
    },

    # ── IN-SPACE PROPELLANT DEPOTS ───────────────────────────────────────────
    {
        "name":            "Orbital propellant depot (cryogenic)",
        "domain":          "depot",
        "unit":            "% of stored mass lost per day",
        "value":           0.03,
        "range_low":       0.01,
        "range_high":      0.10,
        "status":          "development",
        "trl":             5,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "A depot beats a spacecraft tank on boil-off for one geometric "
                 "reason: heat leak scales with area and capacity with volume, "
                 "so a big tank leaks proportionally less.  It can also afford "
                 "the cryocooler and the sunshade that a departure stage cannot. "
                 "Nothing has flown; SpaceX's propellant-transfer demonstration "
                 "is the nearest thing in progress.  SCENARIO: 0.03 [0.01, 0.10] %/day has no named basis.  Modelled comparators: under 0.05%/day for a passive, shielded, ten-layer-MLI Centaur-based LEO depot (Honour et al., NTRS 20110013691); 0.5-1.0%/month of LO2 and 2.5-5.0%/month of LH2 under 60-layer MLI, varying with orbit and tank (Perrin & Casler, NTRS 20160012100, Table 11) (General_Research rc-490).",
    },
    {
        "name":            "Depot refuelling flights to escape",
        "domain":          "depot",
        "unit":            "tanker launches per fully-fuelled departure",
        "value":           12,
        "range_low":       8,
        "range_high":      16,
        "status":          "development",
        "trl":             4,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Tanker launches to fill a Starship in LEO before a high-"
                 "energy departure.  NASA OIG IG-26-004, p11, gives more than 10 "
                 "after a depot launch, one every 6 days, and 12 sits inside "
                 "it; the low end is Musk's eight (Aug 2021, per Wikipedia).  "
                 "The high end of 16 has no source, and no SpaceX publication "
                 "states a range.  Carried on the vehicle row as "
                 "`tanker_flights_for_escape` and charged by Module 4 from "
                 "v1.9.0.  Before that, Starship's 27 t to escape — which is "
                 "larger than its GTO payload precisely BECAUSE it assumes "
                 "refuelling — was priced at a single $90M launch.  The vehicle "
                 "row had said so in prose since v1.4.0.  A high-energy asteroid departure scenario: NASA's OIG says lunar HLS needs at least 15 tanker Starships to a LEO depot (IG-26-010, p. 11), a different architecture; GAO counts 16 launches in SpaceX's HLS concept, 14 of them tankers, one the lander and one redacted, so its 16 is not a tanker count either (General_Research rc-355).",
    },
    {
        "name":            "In-space propellant transfer loss",
        "domain":          "depot",
        "unit":            "fraction of transferred mass lost per transfer",
        "value":           0.03,
        "range_low":       0.01,
        "range_high":      0.08,
        "status":          "development",
        "trl":             4,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "Chill-down of the receiving tank, residuals in the transfer "
                 "line, and ullage settling.  The 1% low end is consistent with "
                 "a ground LH2 transfer study (0.00-0.24 wt% with a "
                 "variable-speed pump, 0.76-1.06 wt% fixed-speed; Krog & "
                 "Berstad, arXiv:2512.04609, a preprint), which assumes "
                 "space-rated pump hardware nobody has flown.  Cryogenic transfer in microgravity "
                 "has been done at small scale (Robotic Refueling Mission, "
                 "storables) and never at stage scale.  Not modelled by Module 4 "
                 "— tanker flights are charged, transfer losses are not.  The 3% midpoint and 8% upper end are engineering SCENARIOS with no stage-scale space-transfer source; the ground export-terminal study bounds only the low end (General_Research rc-680).",
    },
    {
        "name":            "ISRU propellant depot (asteroid water)",
        "domain":          "depot",
        "unit":            "USD per kg of propellant delivered to depot",
        "value":           50.0,
        "range_low":       20.0,
        "range_high":      200.0,
        "status":          "concept",
        "trl":             3,
        "reference_year":  _REF_YEAR_STORAGE,
        "notes": "The endpoint the whole pipeline points at: water mined, "
                 "electrolysed or simply boiled, and left in orbit for the next "
                 "vehicle.  Carried as `isru_processing_usd_per_kg` in Module 4, "
                 "where it prices the ISRU return propellant a mission makes for "
                 "ITSELF.  Selling propellant to a third party is a different "
                 "market with a different depth, and Module 2 does not price it "
                 "— the in-space demand ceilings cover materials, not fuel.  The $50/kg [20, 200] is a legacy flat fee with no source or derivation.  spacecost.query charges it on return propellant made on site, so it is a self-production processing cost, not a depot sale price; economicspace has not used it since calc 1.32.0, which charges energy and a plant instead (General_Research rc-435).",
    },
]

say(f"OK  Storage reference loaded - {len(STORAGE_REFERENCE)} systems "
      f"({len({s['domain'] for s in STORAGE_REFERENCE})} domains)")
