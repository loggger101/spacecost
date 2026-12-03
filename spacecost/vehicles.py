# -*- coding: utf-8 -*-
"""Launch vehicle reference table: 76 vehicles, one row each, every row cited.

Extracted verbatim from economicspace modules/transportation.py, pipeline_version 1.14.0,
commit b0b18b2de301653ee23de1bd3779867ae5b617a1 (2026-09-04).  Re-audited and
expanded from 36 to 76 rows at pipeline_version 1.16.0 (2026-09-23).
"""

import math
from typing import List

import numpy as np

from ._log import say
from .fairings import FAIRINGS

# ─────────────────────────────────────────────────────────────────────────────
# LAUNCH VEHICLE REFERENCE TABLE
# ─────────────────────────────────────────────────────────────────────────────
# One row per vehicle CONFIGURATION.  $/kg-to-LEO is the headline figure;
# $/kg-to-GTO and $/kg-to-escape are list_price_usd divided by the
# corresponding payload mass for that destination.
#
# For reusable vehicles the payload masses MUST be self-consistent with the
# stated list price's recovery mode (e.g. Falcon Heavy partial-reuse $97M
# pairs with the partial-reuse payload, NOT the 63.8 t all-expendable max).
# A different recovery mode is a different price, so it is a different ROW:
# that is why Falcon 9 and Falcon Heavy each appear twice.
#
# Sources cited inline in each row's `notes`; reference_year tags staleness.
#
# ─── THE HEADLINE IS THE CENTRE OF ITS BAND  (v1.16.0) ──────────────────────
# A row states EITHER one figure, where the source gives one, OR the low and
# high ends of its credible range.  With a range, the headline price and
# payload are DERIVED as the geometric centre of the band (`band_centre`), so
# a wide range lands in the middle rather than at whichever end was to hand.
# The bands themselves were chosen conservatively: where the source is a
# target (anything not yet flying) the target is the optimistic end, because
# launch-vehicle targets are optimistic by construction, and the other end is
# what the vehicle has actually shown or what a comparable one costs.
#
# ─── PAYLOAD SEMANTICS: 0 AND NaN ARE DIFFERENT  (v1.16.0) ──────────────────
#   0     the vehicle does not go there at all (Electron to GTO)
#   NaN   it could, but no figure is published, and this table will not
#         invent one.  `cheapest_launch_to` drops both, since neither is a
#         price, but only one of them is a statement about the vehicle.
#
# `payload_escape_kg` is C3 ≈ 0 where published, else trans-lunar injection
# (C3 ≈ -2, slightly easier) or Mars transfer (C3 ≈ 8-15, harder).  Which one
# is in each row's notes.

# ─── SCHEMA ADDED v1.9.0 ─────────────────────────────────────────────────────
# Five fields, applied to every row by _apply_launch_defaults() below so that a
# conventional rocket only has to state what makes it unusual:
#
#   launch_type    chemical_rocket | kinetic | maglev | gun | airbreathing |
#                  tether.  The table used to assume every launcher was a
#                  chemical rocket, which meant the alternatives could not be
#                  written down at all; not that they had been rejected.
#   origin         earth_surface | lunar_surface.  A lunar mass driver or
#                  elevator is a launch system whose $/kg is an order of
#                  magnitude below anything on this list, and it is only
#                  reachable AFTER there is something on the Moon.  Module 4
#                  models Earth departure only, so non-Earth origins are gated.
#   trl            Technology readiness, 1-9, same scale as the propellants.
#   max_accel_g    Peak axial acceleration the payload sees.  A rocket is 4-6 g.
#                  The 6.0 every chemical rocket without its own figure takes
#                  is a SCREENING DEFAULT, not a vehicle's load: SpaceX gives
#                  +6.0 g for heavy-class Falcon payloads and +8.5 and +11.0 g
#                  for medium and light Falcon 9 ones (user's guide Table
#                  5-3); ULA up to 4.6 g steady state late in booster flight
#                  beside a separate +6.5 g design limit; Electron's maximum
#                  predicted environment, +7.5 g, includes dynamic loads.
#                  Those are different measures (General_Research rc-1025).
#                  It is in this table because it is DISQUALIFYING for the
#                  kinetic launchers: SpinLaunch is ~10,000 g and a gun is
#                  ~30,000 g, which passes propellant and steel and destroys
#                  every mining rig, optic and reaction wheel in the catalog.
#   tanker_flights_for_escape
#                  Refuelling flights the escape-payload figure assumes.  Zero
#                  for everything that reaches escape in one launch.  Starship's
#                  own notes field has said "Module 4 should add ~$90M ×
#                  N_tankers" since v1.4.0 and nothing ever did, so its 27 t to
#                  escape was being priced at one launch.  Now it is a column
#                  rather than a sentence, and Module 4 reads it.
#
# ─── SCHEMA ADDED v1.16.0 ────────────────────────────────────────────────────
# Stated on every row (no default, because a wrong default here is silent):
#
#   country          who builds and flies it.
#   availability     open | restricted | government_only | sold_out |
#                    unavailable.  `status` says whether it FLIES; this says
#                    whether YOU can buy it.  Atlas V is operational and
#                    sold out.  A Chinese or Russian vehicle is operational and,
#                    for any payload with US-controlled parts or a Western
#                    operator, not a real option (`restricted`).  Kept separate
#                    from `status` so the Module 4 gate is unchanged.
#   core_propellant  kerolox | methalox | hydrolox | hypergolic | solid |
#                    propalox | not_applicable.  The core or first stage at
#                    liftoff, strap-on boosters excluded.
#   first_flight_year  first launch of the full vehicle in this
#                    configuration, orbital or not; None if it has not flown.
#   price_basis      published | contract | reported | estimate | target.
#                    How much the price column should be trusted.
#
# Defaulted when a row does not state them:
#
#   reusability      expendable | first_stage | side_boosters | partial |
#                    full | not_applicable.  Default expendable.
#   list_price_usd_low / _high, payload_{leo,gto,escape}_kg_low / _high
#                    the credible band.  A row with one figure gets a band of
#                    zero width.  A row with a band gets its headline DERIVED
#                    as the band's geometric centre; stating both raises.
#
# DERIVED, never typed (a row that types one raises at import):
#
#   fairing_volume_m3, fairing_basis        from fairings.FAIRINGS, by name;
#                                           see that module.  `notes` gains a
#                                           closing "Fairing volume:" sentence
#                                           naming the source.  (v1.17.0)
#   usd_per_kg_to_{leo,gto,escape}          list_price_usd / payload
#   usd_per_kg_to_{leo,gto,escape}_low      list_price_usd_low / payload_high
#   usd_per_kg_to_{leo,gto,escape}_high     list_price_usd_high / payload_low
#
# All rounded to whole dollars.  Until v1.16.0 the headline $/kg was typed
# beside the price and payload it restates, and a test at 1% was the only thing
# holding the three together.  Deriving it removes the way that goes wrong.
_LAUNCH_DEFAULTS = {
    "launch_type":               "chemical_rocket",
    "origin":                    "earth_surface",
    "trl":                       9,
    "max_accel_g":               6.0,
    "tanker_flights_for_escape": 0,
    "reusability":               "expendable",
}

_REF_YEAR_LAUNCH = 2026

# EUR -> USD for the European rows, and the 2026 SpaceX price rise used to
# carry older Falcon Heavy quotes forward.  Named so the notes can say which.
_USD_PER_EUR = 1.15
_SPACEX_2026_RISE = 74 / 70     # Falcon 9 list price, $70M -> $74M, Feb 2026

LAUNCH_VEHICLES_REFERENCE: List[dict] = [
    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL — UNITED STATES
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Falcon 9 (reusable)",
        "operator":                      "SpaceX",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "kerolox",
        "first_flight_year":             2010,
        "payload_leo_kg_low":            17_400,    # demonstrated Starlink stack
        "payload_leo_kg_high":           17_500,    # SpaceX reusable figure
        "payload_gto_kg":                 5_500,    # reusable drone-ship (8,300 is EXPENDABLE)
        "payload_escape_kg":              2_500,    # C3=0 reusable estimate (expendable row lifts 4,020)
        "list_price_usd":            74_000_000,    # SatBase 2026-02 price hike (was $70M)
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: SpaceX list price (raised to $74M Feb 2026 per SatBase) + "
                 "Falcon 9 Payload User's Guide.  All payload figures are the "
                 "drone-ship recovery (reusable) config; see the expendable row. "
                 "689 launches, 2 in-flight failures (CRS-7, Starlink 9-3) as of "
                 "mid-2026.  The LEO low end is the ~17.4 t Starlink stack "
                 "actually flown, to a LOW insertion orbit: a customer payload "
                 "to a 400-500 km orbit gets less.  Comparator: SSC's two Jul 2026 NSSL Lane 1 task orders, $1.6B for 18 Vandenberg launches, ~$88.9M each by arithmetic, and NASA's ~$100M NEO Surveyor order, both full-service awards, not the commercial list price (General_Research rc-338).",
    },
    {
        "name":                          "Falcon 9 (expendable)",
        "operator":                      "SpaceX",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "kerolox",
        "first_flight_year":             2010,
        "payload_leo_kg":                22_800,
        "payload_gto_kg":                 8_300,
        "payload_escape_kg":              4_020,    # Mars transfer, SpaceX figure
        "list_price_usd_high":      120_000_000,
        "list_price_usd_low":        90_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: SpaceX payload figures; 22,800 kg LEO is also Zapata "
                 "2017 (NASA, 'State of Play', p16).  SpaceX does not "
                 "publish an expendable price; $90-120M is the range implied by "
                 "NASA and NSSL task orders flown expendable, in nominal "
                 "dollars; the headline is the centre of that range.  The same "
                 "chart prices NASA LSP Class C science at $92M and DoD GPS at "
                 "$97M in 2017 dollars, $124M and $131M at CPI-U x1.3484 (Dec "
                 "2017 to Aug 2026), above the band's top.  "
                 "Escape is the published Mars-transfer figure, which is "
                 "harder than C3=0 and so conservative for it.",
    },
    {
        "name":                          "Falcon Heavy (reusable side cores)",
        "operator":                      "SpaceX",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "reusability":                   "side_boosters",
        "core_propellant":               "kerolox",
        "first_flight_year":             2018,
        "payload_leo_kg":                30_000,    # conservative partial-reuse figure
        "payload_gto_kg":                 8_000,    # SpaceX: "$97M, up to 8 t to GTO"
        "payload_escape_kg":              3_500,    # partial-reusable interplanetary
        "list_price_usd_high": int(round(97_000_000 * _SPACEX_2026_RISE, -6)),
        "list_price_usd_low":        97_000_000,    # SpaceX list price (2022)
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: SpaceX $97M (2022) for up to 8 t to GTO with boosters "
                 "recovered, the dated published anchor.  NASA's X-Hab 2025 report (NTRS 20250005924, Table 19, p. 109) lists it from SpaceX's website, with $107.9M in a 2025-adjusted column whose method it does not give.  The $100M centre and $103M high end are this row's own derivation: an ESTIMATE for 2026, not a 2026 published price (General_Research rc-554).  The high end carries that forward by the Feb 2026 Falcon "
                 "9 rise ($70M -> $74M) to $103M, since SpaceX raised one and the "
                 "other quote is four years old.  SpaceX publishes no LEO figure "
                 "tied to this config: 30 t is the figure in Wikipedia's launcher "
                 "comparison, a SCENARIO.  SpaceX's June 2026 EU prospectus gives "
                 "Falcon Heavy about 64 t (63,800 kg) to LEO and describes "
                 "side-booster recovery (sec. 4.3.10, pp. 59, 96), but ties the "
                 "figure to no recovery profile; it is the 63.8 t this table "
                 "gives the expendable row, so it is not taken for this "
                 "recovery row (General_Research "
                 "rc-408).  The 57 t this row carried until v1.16.0 had no "
                 "source and is gone rather than kept as an optimistic end: "
                 "the headline is now the centre of each band, so an unsourced "
                 "end would move it.  13 flights, 13 "
                 "successes; 1 of 3 centre-core landings.",
    },
    {
        "name":                          "Falcon Heavy (expendable)",
        "operator":                      "SpaceX",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "kerolox",
        "first_flight_year":             2018,
        "payload_leo_kg":                63_800,
        "payload_gto_kg":                26_700,
        "payload_escape_kg":             16_800,    # Mars transfer
        "list_price_usd_high":      178_000_000,    # NASA, Europa Clipper (2021)
        "list_price_usd_low":       150_000_000,    # SpaceX (2017)
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: SpaceX $150M (2017) for the fully expendable config "
                 "is the low end.  The high end is what NASA paid for the "
                 "Falcon Heavy that launched Europa Clipper, $178M (NASA OIG "
                 "IG-24-001, p24; awarded 2021), a government full-service "
                 "price the band spans by decision.  Until 0.8.0 the high end "
                 "was the $150M carried forward by the 2026 Falcon 9 rise "
                 "($159M), and the centre $154M.  This row mixes nominal "
                 "years: the 2017 low end is $202M at CPI-U x1.3484 (Dec 2017 "
                 "to Aug 2026), above the high end.  The "
                 "63.8 t LEO figure (Zapata 2017, NASA, 'State of Play', p16) "
                 "has never been flown; no Falcon Heavy "
                 "payload has come close to it.  Volume, not mass, binds first "
                 "at this size: the fairing is the Falcon 9 fairing.  Comparator: NASA's $256.6M Dragonfly Falcon Heavy award is firm-fixed-price and includes other mission-related costs, a scope above this band, not a replacement (General_Research rc-323).",
    },
    {
        "name":                          "SLS Block 1",
        "operator":                      "NASA",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "government_only",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2022,
        "payload_leo_kg":                95_000,    # 200 km, 28.5 deg
        "payload_gto_kg":                np.nan,    # none published
        "payload_escape_kg":             27_000,    # TLI, ">27 t"
        "list_price_usd_high":    2_800_000_000,
        "list_price_usd_low":     2_500_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: NASA OIG — $2.2B SLS production + $568M ground systems "
                 "per launch (IG-22-003, Nov 2021), and 'at least $2.5B' recurring "
                 "(Oct 2023).  Launch vehicle ONLY: the widely quoted ~$4.1B is "
                 "per Artemis flight and includes Orion and its service module. "
                 "Artemis I (Nov 2022) and Artemis II (crewed, Apr 2026).  In Feb "
                 "2026 NASA cancelled Block 1B and the Exploration Upper Stage "
                 "and standardised on this configuration.  It has only ever flown "
                 "Orion; the fairing volume is the cargo configuration NASA "
                 "documents for it, which has not flown.  Boundary: SLS vehicle production plus ground systems per launch, a government cost, not a launch-service price.  The high end is about IG-22-003's $2.2B + $568M (Fig. 7); the low end is IG-24-001's 'at least $2.5B', whose Table 1 sums $2,489.7M per Block 1B launch without SE&I; $2.65B is their midpoint.  Report-year dollars, not converted to 2026: reference_year is the row's vintage (General_Research rc-619).",
    },
    {
        "name":                          "Atlas V 551",
        "operator":                      "ULA",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "sold_out",
        "core_propellant":               "kerolox",
        "first_flight_year":             2006,
        "payload_leo_kg":                18_814,
        "payload_gto_kg":                 8_900,
        "payload_escape_kg":              6_500,
        "list_price_usd":           211_000_000,
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: ULA RocketBuilder $153M base (2016), carried to 2026 "
                 "dollars by CPI-U (Dec 2016 to Aug 2026, x1.3771): $211M.  "
                 "Until 0.6.0 the 2016 figure stood unescalated.  Government missions "
                 "add $30-80M for mission assurance (SpaceNews 2024).  NOT FOR "
                 "SALE: ULA stopped selling Atlas V in Aug 2021 and every "
                 "remaining vehicle is allocated, the last of them to Starliner. "
                 "Kept because its flight record is the reference that newer "
                 "vehicles' prices are argued against.  LEO payload: Atlas V "
                 "Launch Services User's Guide Rev 11 (Mar 2010), Table "
                 "2.6.5-2f, single burn to 200 km, 18,814 kg of payload system "
                 "weight, adapter included.  Zapata 2017 (NASA, 'State of "
                 "Play', p16) charts 18,856 kg to 200 km / 28.5 deg, 42 kg "
                 "above it.  The 18,850 kg high end this row carried until "
                 "0.15.0 matches no table in the guide.",
    },
    {
        "name":                          "Vulcan Centaur VC2",
        "operator":                      "ULA",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "methalox",
        "first_flight_year":             2024,
        "payload_leo_kg":                16_300,
        "payload_gto_kg":                 8_300,
        "payload_escape_kg_low":          3_600,    # C3 +20 km2/s2, UG Table 2.2.5-1
        "payload_escape_kg_high":         6_200,    # TLI, C3 -2 km2/s2
        "list_price_usd":           110_000_000,
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: ULA 'starting at $110M', which is the smallest "
                 "configuration, so this row is the only one it prices "
                 "directly.  LEO: Vulcan User's Guide (Oct 2023), Table "
                 "2.2.1-1, 16,300 kg to the 407 km / 51.6 deg ISS orbit.  Escape endpoints: Vulcan User's Guide (Oct 2023), Table 2.2.5-1, VC2S: 6,200 kg to TLI at C3 -2 km2/s2 and 3,600 kg at C3 +20 km2/s2.  The table has no C3=0 case, so the centre and the escape $/kg are a composite summary of two energies, not a C3=0 rating (General_Research rc-996).  Maiden "
                 "flight carried Peregrine, Jan 2024: Cert-1, 8 Jan 2024, with "
                 "Peregrine Mission One (ULA, Vulcan Cert-1 mission page; "
                 "General_Research rc-843).",
    },
    {
        "name":                          "Vulcan Centaur VC4",
        "operator":                      "ULA",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "methalox",
        "first_flight_year":             2025,
        "payload_leo_kg":                21_400,
        "payload_gto_kg":                11_600,
        "payload_escape_kg_low":          6_000,    # C3 +20 km2/s2, UG Table 2.2.5-1
        "payload_escape_kg_high":         9_100,    # TLI, C3 -2 km2/s2
        "list_price_usd_high":      130_000_000,
        "list_price_usd_low":       110_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "LEO: Vulcan User's Guide (Oct 2023), Table 2.2.1-1, 21,400 kg "
                 "to the 407 km / 51.6 deg ISS orbit, on the long upper stage.  ULA's $110M is a "
                 "STARTING price and each pair of GEM 63XL boosters adds to it; "
                 "$130M is an estimate, not a quote.  Two of four Vulcan flights "
                 "to Feb 2026 had a GEM 63XL anomaly (a lost nozzle Oct 2024, a "
                 "malfunction Feb 2026) that the core stage flew through.  Comparator: SSC's FY26 NSSL award, $428M for two ULA missions, $214M each by arithmetic, a mission-assurance bundle of unstated configuration, not a list price (General_Research rc-321).  Escape endpoints: Vulcan User's Guide (Oct 2023), Table 2.2.5-1, VC4S: 9,100 kg to TLI at C3 -2 km2/s2 and 6,000 kg at C3 +20 km2/s2.  The table has no C3=0 case, so the centre and the escape $/kg are a composite summary of two energies, not a C3=0 rating (General_Research rc-996).  The LEO figure is the VC4L's (long Centaur V) ISS case, 21,400 kg (Table 2.2.1-1); the 171 m3 fairing is the standard 15.5 m envelope, and the long fairing by the same frustum method on the guide's stations (pp. 4-8, 4-9) is 273 m3.  The two fields are different configurations (General_Research rc-998).",
    },
    {
        "name":                          "Vulcan Centaur VC6",
        "operator":                      "ULA",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "methalox",
        "first_flight_year":             2026,  # V-012, a VC6L, 15 Nov 2026; failed
        "trl":                           8,     # a judgement; see notes
        "payload_leo_kg_low":            25_600,
        "payload_leo_kg_high":           27_200,    # with RL10E / early ULA figure
        "payload_gto_kg_low":            14_400,
        "payload_gto_kg_high":           15_300,    # with RL10E
        "payload_escape_kg_low":          7_600,    # C3 +20 km2/s2, UG Table 2.2.5-1
        "payload_escape_kg_high":        11_300,    # TLI, C3 -2 km2/s2
        "list_price_usd_high":      150_000_000,
        "list_price_usd_low":       110_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "LEO band spans two orbits: 25,600 kg to the 407 km / 51.6 deg "
                 "ISS orbit (Vulcan User's Guide, Oct 2023, Table 2.2.1-1, long "
                 "upper stage) and 27,200 kg to 200 km / 28.7 deg (ULA technical "
                 "summary, 2022); the GTO high end is the RL10E-upgraded "
                 "Centaur.  Until v1.16.0 this row priced VC6 "
                 "at $110M, which is ULA's STARTING price for the smallest "
                 "config; six GEM 63XLs are not free, and $150M is an estimate with no build-up: the band runs from that starting price across an unpriced six-booster adder (General_Research rc-500). "
                 "Its old 7,200 kg 'escape' figure was the GEO payload.  Escape endpoints: Vulcan User's Guide (Oct 2023), Table 2.2.5-1, VC6S: 11,300 kg to TLI at C3 -2 km2/s2 and 7,600 kg at C3 +20 km2/s2.  The table has no C3=0 case, so the centre and the escape $/kg are a composite summary of two energies, not a C3=0 rating (General_Research rc-996).  The first VC6, V-012, a "
                 "VC6L (six solids, a longer fairing and the LEO-optimised "
                 "Centaur V), launched on 15 Nov 2026 and failed to deliver its "
                 "Amazon Leo satellites to orbit (ULA, Vulcan Leo 1 mission page "
                 "and updates, 15-18 Nov 2026; ULA's 18 Nov fuel-supply "
                 "assessment is preliminary).  first_flight_year is that "
                 "launch, successful or not, as the column defines it; until "
                 "data contract 1.29.0 it was blank.  The flight does not "
                 "demonstrate the VC6S high-energy payloads above, and TRL 8 is "
                 "a judgement for a configuration of a flying vehicle "
                 "(General_Research rc-501, rc-997).  The LEO figure is the "
                 "VC6L's (long Centaur V) ISS case, 25,600 kg (User's Guide Table "
                 "2.2.1-1), and ULA lists the VC6L that flew Leo 1 with the longer "
                 "fairing; the 171 m3 here is the standard 15.5 m envelope, and the "
                 "long one by the same frustum method (pp. 4-8, 4-9) is 273 m3.  "
                 "The two fields are different configurations (General_Research "
                 "rc-998).",
    },
    {
        "name":                          "New Glenn",
        "operator":                      "Blue Origin",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             2025,
        "payload_leo_kg":                45_000,
        "payload_gto_kg":                13_600,
        "payload_escape_kg":              7_000,    # TLI
        "list_price_usd_high":      110_000_000,
        "list_price_usd_low":        68_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Blue Origin / Wikipedia, $68-110M reported range.  "
                 "Until v1.16.0 this row used the LOW end; the headline is now "
                 "the centre of the range.  Three flights: NG-1 Jan 2025 (orbit, booster "
                 "lost), NG-2 Nov 2025 (ESCAPADE, first landing), NG-3 Apr 2026 "
                 "(first booster reuse, but BlueBird 7 was left in an "
                 "off-nominal orbit).  The 45 t LEO figure has not been flown.  Comparator: NASA's $20M ESCAPADE task order (2023), an early-flight award with its own risk and scope, not a current price (General_Research rc-328).",
    },
    {
        "name":                          "Electron",
        "operator":                      "Rocket Lab",
        "country":                       "USA / New Zealand",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "kerolox",
        "first_flight_year":             2017,
        "payload_leo_kg":                   300,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_low":         7_100_000,    # 10-Q FY2026 Q1: Q1 2025 actual
        "list_price_usd_high":        9_300_000,    # 10-Q FY2026 Q1: Q1 2026 actual
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Rocket Lab Form 10-Q FY2026 Q1, MD&A: revenue per "
                 "launch was $9.3M in Q1 2026 and $7.1M in Q1 2025, which "
                 "are the band's ends; the filing puts the rise down to "
                 "customer mix and mission complexity, and gives cost per "
                 "launch as $5.4M and $5.7M.  Until 0.7.0 the row carried "
                 "$7.5M, attributed to this filing, which does not contain "
                 "it.  Payload User's Guide v8.0: up to 300 kg LEO, nominal 200 "
                 "kg to 500 km SSO; the 320 kg high end this row carried until "
                 "0.15.0 is not in the guide.  Small-sat "
                 "dedicated; useful for prospector probes only.  Its Photon "
                 "kick stage did send CAPSTONE (~25 kg) to the Moon, but that "
                 "is a spacecraft bus, not a launch capability, so escape is 0.",
    },
    {
        "name":                          "Alpha",
        "operator":                      "Firefly Aerospace",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "kerolox",
        "first_flight_year":             2021,
        "payload_leo_kg":                 1_030,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       19_000_000,
        "list_price_usd_low":        19_000_000,
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Firefly's Alpha Payload User's Guide v5.2 (Jul 2025), p. 3: $19M for a dedicated commercial launch service, the latest dated Firefly price; v5.3 (Sep 2026) gives none.  Until data contract 1.30.0 the row carried an undated Firefly $15-17.6M (General_Research rc-322).  Small-lift kerolox.  Seven flights "
                 "to Mar 2026: 3 successes, 2 partial failures, 2 failures (the "
                 "latest Apr 2025), then a clean return to flight Mar 2026. "
                 "Listed for market completeness at the bottom end.  Firefly's FY2025 10-K counts seven launches by 31 Dec 2025 and five completed successfully, where its own mission page dates Flight 7 to 11 Mar 2026; the count above keeps its date and its partial-failure split (rc-341).",
    },
    {
        "name":                          "Minotaur IV",
        "operator":                      "Northrop Grumman",
        "country":                       "USA",
        "status":                        "operational",
        "availability":                  "government_only",
        "core_propellant":               "solid",
        "first_flight_year":             2010,
        "payload_leo_kg_low":             1_591,
        "payload_leo_kg_high":            1_735,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       76_000_000,
        "list_price_usd_low":        50_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "The price band is MIXED-YEAR, a scenario rather than a 2026 estimate: $50M is the nominal 2010 quote (Spaceflight Now, 18 Nov 2010) and $76M the same quote in 2026 dollars.  NASA OIG IG-11-012 gives ~$50M for 2012 launch services and a $63M 2012-2020 average (p. 12, Table 4); FAA AST's 2016 fact sheet $46M (General_Research rc-617).  "
                 "Source: Wikipedia — ~$50M (2010), carried to 2026 dollars by "
                 "CPI-U (Dec 2010 to Aug 2026, x1.5155) for the high end; it "
                 "used x1.45, an annual chain that stopped at 2024, until 0.6.0.  "
                 "Payload low end: Wikipedia's infobox, 200 km / 28.5 deg; the "
                 "User's Guide 2.5 (Nov 2025) gives curves in section 3.3, "
                 "counting the separation system and adapter as payload.  The "
                 "1,735 kg high end is FAA AST's (2010 U.S. Commercial Space Transportation Developments and Concepts, p. 24, from Orbital's Minotaur IV Fact Sheet, endnote 53, p. 100), with no orbit given, so it is not on the low end's 200 km / 28.5 deg basis (General_Research rc-193).  "
                 "US GOVERNMENT MISSIONS ONLY: it "
                 "flies surplus Peacekeeper ICBM motors, which law restricts to "
                 "government use.  Still flying (NROL-174 Apr 2025, STP Apr "
                 "2026).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL — RUSSIA
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Soyuz-2.1a",
        "operator":                      "Roscosmos",
        "country":                       "Russia",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2004,
        "payload_leo_kg_low":             6_800,    # Plesetsk, 72 deg
        "payload_leo_kg_high":            7_460,    # Vostochny, 51.6 deg
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       35_000_000,
        "list_price_usd_low":        30_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia (Soyuz-2) payloads by launch site.  Price "
                 "estimated against the 2018 $35M quote for a 2.1b without an "
                 "upper stage.  Flies Progress and crewed Soyuz.  Effectively "
                 "unavailable to Western customers under sanctions.  The proxy is not like-for-like: TASS (2018) gives about $35M for a Soyuz-2.1 without Fregat, variant and scope unstated, in 2018 dollars; $30M-$35M is a scenario band below it (General_Research rc-502).",
    },
    {
        "name":                          "Soyuz-2.1b",
        "operator":                      "Roscosmos",
        "country":                       "Russia",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2006,
        "payload_leo_kg_low":             7_730,    # Plesetsk
        "payload_leo_kg_high":            8_670,    # Baikonur
        "payload_gto_kg_low":             2_900,    # with Fregat, from Russian soil
        "payload_gto_kg_high":            3_250,    # from Kourou, ended 2022
        "payload_escape_kg":              2_400,
        "list_price_usd":            48_500_000,    # Glavkosmos 2018 with Fregat
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Glavkosmos / TASS 2018 price ($48.5M w/ Fregat), a nominal 2018 price not carried to 2026 dollars, and quoted for a 'Soyuz-2.1' with Fregat without naming 2.1a or 2.1b: a historical proxy for this variant (General_Research rc-620); "
                 "payloads from Wikipedia by launch site.  The 3,250 kg GTO "
                 "figure this row used until v1.16.0 was the Kourou one, and "
                 "Soyuz has not flown from Kourou since Feb 2022.  Effectively "
                 "unavailable to Western customers under sanctions.",
    },
    {
        "name":                          "Angara A5",
        "operator":                      "Khrunichev / Roscosmos",
        "country":                       "Russia",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2014,
        "payload_leo_kg":                24_500,    # 200 km x 60 deg
        "payload_gto_kg_low":             5_400,    # with Briz-M
        "payload_gto_kg_high":            7_500,    # with KVTK, not yet flown
        "payload_escape_kg":             np.nan,
        "list_price_usd":           100_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Khrunichev's 2019 financial report via BBC Russian, "
                 "production cost 7.0 billion rubles against a 2024 target of "
                 "4.0: $108M at the 2019 rate and $95M at 2021's, either side of "
                 "this $100M.  LEO: 24.5 t (Khrunichev, via BBC; Roscosmos, 24-"
                 "24.5 t, Scientific Russia, 2024).  Five flights "
                 "since 2014, one partial failure; first from Vostochny Apr "
                 "2024.  Replaces Proton.  Sanctions-restricted.",
    },
    {
        "name":                          "Proton-M",
        "operator":                      "Khrunichev / Roscosmos",
        "country":                       "Russia",
        "status":                        "operational",
        "availability":                  "sold_out",
        "core_propellant":               "hypergolic",
        "first_flight_year":             2001,
        "payload_leo_kg_low":            21_000,
        "payload_leo_kg_high":           23_000,
        "payload_gto_kg_low":             6_300,    # GTO-1500
        "payload_gto_kg_high":            6_920,    # GTO-1800
        "payload_escape_kg":              4_300,    # ExoMars 2016 stack (TGO + Schiaparelli), to Mars
        "list_price_usd":            65_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: FAA AST's 2018 Proton M fact sheet, an 'Estimated Price per Launch' of $65M, which GAO-17-609 (Table 4, p. 30) repeats from FAA data and calls a public-information estimate that a customer's price departs from (p. 21): a dated agency estimate in nominal dollars, not a 2026 quote (General_Research rc-724).  LEO: ILS Proton Mission "
                 "Planner's Guide Rev 7, Table 2.2-1, circular 180 km on three "
                 "stages: 22 t at 64.8 deg, 23 t at 51.5 deg, 21 t at 72.6 deg. "
                 "116 launches, 9 failures "
                 "and 2 partial.  Being retired: no new contracts are expected "
                 "and the last manifested flights are for 2029.  Escape is "
                 "the ExoMars 2016 Mars departure, a flown figure: the TGO "
                 "plus Schiaparelli stack, 4,332 kg including fuel on "
                 "Proton-M/Breeze-M (ESA ExoMars Factsheet, 17 Oct 2016), "
                 "rounded to 4,300 kg; not the orbiter alone "
                 "(General_Research rc-838).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL — EUROPE
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Ariane 6 (A62)",
        "operator":                      "ArianeGroup / ESA",
        "country":                       "Europe",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2024,
        "payload_leo_kg_low":            10_300,
        "payload_leo_kg_high":           10_350,
        "payload_gto_kg":                 4_500,
        "payload_escape_kg_low":          3_000,    # no matched source
        "payload_escape_kg_high":         3_500,    # lunar transfer, UM s2.4.6
        "list_price_usd_high": int(round(100_000_000 * _USD_PER_EUR, -6)),
        "list_price_usd_low":        80_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Price €100M (2024 est.) at $1.15/€ = $115M, an estimate "
                 "with no institutional source: Arianespace publishes no list "
                 "price (contracts are negotiated) and the ESA Ariane 6 "
                 "overview, which this row once cited, states payloads only: "
                 "approximately 10.3 t LEO, so the 10,350 kg high end is a "
                 "tolerance, not a source.  "
                 "Against the ~€70M this row used to assume.  "
                 "Worse $/kg than A64, which is the usual result when a vehicle "
                 "is flown below its designed lift.  Fleet-wide, all configurations: ten Ariane 6 flights through VA271 (24 Nov 2026; ESA launch inventory to VA270, Arianespace's VA271 report), one partial failure: VA262, the Jul 2024 qualification flight, deployed its satellites to the target orbit but did not perform the third Vinci boost or its two planned capsule releases (Arianespace task-force update, 31 Jul 2024).  A fleet count, not an A62 reliability (General_Research rc-1012).  Escape band: 3,500 kg is the User's Manual Issue 2 Rev 0 lunar-transfer case, 200 x 400,000 km at 6 deg (s2.4.6, p. 2-11); its Earth-escape case is 2,600 kg at v-infinity 2.5 km/s, C3 6.25 (s2.4.5).  The 3,000 kg low end has no matched source, so the band and its $/kg mix targets, and no C3=0 rating is published (General_Research rc-1011).  Comparator: ESA's 2025 Copernicus contract list values Arianespace's Sentinel-1D alternative launcher service, an Ariane 62, at EUR 82,070,773, near this band's low end.  The award does not itemise its scope or price year and is not a tariff, so the estimate stands (General_Research rc-457).",
    },
    {
        "name":                          "Ariane 6 (A64)",
        "operator":                      "ArianeGroup / ESA",
        "country":                       "Europe",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2026,
        "payload_leo_kg_low":            21_500,
        "payload_leo_kg_high":           21_650,
        "payload_gto_kg":                11_500,
        "payload_escape_kg_low":          8_000,    # no matched source
        "payload_escape_kg_high":         8_600,    # lunar transfer, UM s2.4.6
        "list_price_usd_high": int(round(115_000_000 * _USD_PER_EUR, -6)),
        "list_price_usd_low":       115_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "€115M at $1.15/€ = $132M as the high end, an "
                 "estimate with no institutional source (Arianespace publishes "
                 "no list price; the ESA overview states payloads only), with the $115M this row used to carry "
                 "as the low end.  The €115M is a target in 2014 economic "
                 "conditions, not a 2018 estimate (Assemblée nationale, Rapport "
                 "d'information no. 1438, 2018, printed p. 36); it is converted "
                 "without escalation, and the low end has no stated range "
                 "method.  The same report records a press-reported $130M A64 "
                 "transition price (printed p. 62), and Euronews (Jul 2024) "
                 "repeats €115M; both are comparators (General_Research "
                 "rc-700).  Payload: the ESA overview's approximately "
                 "21.6 t LEO; the 21,500 and 21,650 kg ends are a tolerance "
                 "around it, and the VA269 launch kit (Jun 2026) gives "
                 "approximately 22 t after the P160C booster upgrade.  "
                 "Four-booster config; first flew Feb 2026.  Escape band: 8,600 kg is the User's Manual Issue 2 Rev 0 lunar-transfer case, 230 x 400,000 km at 7 deg (s2.4.6, p. 2-11); its Earth-escape case is 6,900 kg at v-infinity 2.5 km/s, C3 6.25 (s2.4.5).  The 8,000 kg low end equals the manual's separate HEO L2 case (s2.4.4, p. 2-10), which does not establish it as this band's source; no C3=0 rating is published (General_Research rc-1011).",
    },
    {
        "name":                          "Vega C",
        "operator":                      "Avio / ESA",
        "country":                       "Europe",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "solid",
        "first_flight_year":             2022,
        "payload_leo_kg":                 2_250,    # 500 km polar, adapter included
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high": int(round(48_000_000 * _USD_PER_EUR, -6)),
        "list_price_usd_low":        37_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Avio / ESA via Wikipedia — €48M (2022) = $55M.  "
                 "The €48M traces to ESA's 2022 contract disclosures: €48.62M for the Sentinel-1C launch-service contract, beside a separate €232M Vega-C launch-services line (ESA, 2022 Copernicus contract awards, p. 1; European Spaceflight).  One institutional contract, not a list price; the $37M low end and $45.1M centre have no recorded source or conversion, so the band is a SCENARIO (General_Research rc-720).  "
                 "Payload: Vega C User's Manual Issue 0 Rev 0, Table 2.4.2.a, "
                 "2,250 kg to 500 km polar at 88 deg, adapter included; its "
                 "Figure 2.4.1.e reads about 2,150-2,250 kg to 700 km SSO.  The "
                 "3,300 kg this row carried until 0.15.0 is not in the manual, "
                 "whose SSO chart stops at 2,700 kg.  VV22 failed Dec 2022 (Zefiro 40 nozzle); "
                 "returned to flight Dec 2024.  Useful for a prospector probe, "
                 "not a mining rig.",
    },
    {
        "name":                          "Spectrum",
        "operator":                      "Isar Aerospace",
        "country":                       "Germany",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "propalox",
        "first_flight_year":             2025,
        "payload_leo_kg":                 1_000,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":     int(round(10_000_000 * _USD_PER_EUR, -5)),
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Isar Aerospace's target of around €10,000/kg, as the European Commission's 2022 EIC ISAERO factsheet (p. 201) gives it, i.e. ~€10M for "
                 "the full 1 t, at $1.15/€, a rate whose date and source are not recorded.  A 2022 target, not a current price or offer: Isar's 2026 pages publish no number (General_Research rc-521).  Maiden flight Mar 2025 lost control "
                 "and fell into the sea; second flight reached orbit Sep 2026. "
                 "One success in two.",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL — JAPAN, INDIA, SOUTH KOREA
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "H3 (24L)",
        "operator":                      "MHI / JAXA",
        "country":                       "Japan",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2025,
        "payload_leo_kg_low":            16_000,
        "payload_leo_kg_high":           16_500,
        "payload_gto_kg_low":             6_500,
        "payload_gto_kg_high":            7_900,
        "payload_escape_kg_low":          4_000,
        "payload_escape_kg_high":         6_000,    # TLI, "over 6 t"
        "list_price_usd_high":       75_000_000,
        "list_price_usd_low":        50_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: JAXA / Wikipedia payloads.  The ¥5B (~$33M) target this "
                 "row used to cite is for the H3-30, the SMALLEST config; the "
                 "four-booster 24L costs more and has no published price, so "
                 "$50-75M is an estimate.  First 24 flight carried HTV-X1, Oct "
                 "2025.  Fleet-wide, all configurations and test flights included: 2 failures in 10 launches through F10 (MMX, 20 Oct 2026), TF1 (Mar 2023) and F8 (Dec 2025, an H3-22S whose payload support structure was damaged, QZS-5 lost) (MHI Past Missions; JAXA launch records; JAXA F8 investigation report, 23 Jul 2026, secs 2.1 and 5.2).  Not a 24L reliability (General_Research rc-1000).  Comparator: JAXA puts H3-24 about 60% above H3-30 (2026-06-08 briefing), ~$52.8M against the H3-30's $33M target at 2024 rates, a cost target rather than a price, inside this band (General_Research rc-379).",
    },
    {
        "name":                          "H3 (30)",
        "operator":                      "MHI / JAXA",
        "country":                       "Japan",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2026,
        "payload_leo_kg":                 4_000,    # H3-30S design, >= 4 t to 500 km SSO
        "payload_gto_kg":                 2_100,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       40_000_000,
        "list_price_usd_low":        33_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: JAXA target ¥5B (~$33M at 2024 rates); no boosters, "
                 "three LE-9s.  The LEO column holds the H3-30S design rating, at "
                 "least 4 t to 500 km SSO (JAXA, 29 Nov 2018, document 44-3, "
                 "slide 2), because no LEO figure is published and SSO is the "
                 "harder orbit; it is a design rating, not a demonstrated "
                 "payload, and the $/kg divided by it carries the same basis.  "
                 "Flight No. 6, 12 Jun 2026, was the Type 30 TEST vehicle, a "
                 "success (JAXA release and June briefing).  JAXA's 20 Nov 2026 "
                 "transition to MHI launch services covers Type 22, and its "
                 "footnote 3 puts F6 outside MHI's services, so 'operational' "
                 "records that the configuration has flown and 'open' "
                 "availability is this row's assumption (General_Research "
                 "rc-999).  JAXA's page gives the target as about ¥5B for "
                 "the light no-booster configuration, with no date or dollar "
                 "figure; the $33M low end is that at 2024 rates, and the $40M "
                 "top is an allowance for exchange-rate and target-year drift, "
                 "a SCENARIO sensitivity and not a sourced price or quote "
                 "(General_Research rc-522).",
    },
    {
        "name":                          "LVM3 (GSLV Mk III)",
        "operator":                      "ISRO",
        "country":                       "India",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "hypergolic",
        "first_flight_year":             2017,
        "payload_leo_kg_low":             8_000,
        "payload_leo_kg_high":           10_000,
        "payload_gto_kg_low":             4_000,
        "payload_gto_kg_high":            4_200,
        "payload_escape_kg_low":          2_000,
        "payload_escape_kg_high":         3_000,    # TLI
        "list_price_usd_high":       51_000_000,
        "list_price_usd_low":        42_000_000,    # ISRO ₹402 crore
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: ISRO ₹402 crore (~$42M) cost, and ~$51M NSIL commercial "
                 "rate; payloads from the ISRO user manual via Wikipedia.  ISRO's own pages give 8,000 kg to 600 km LEO and a '10-tonne class'; neither gives the 8,940 kg centre or says the band is one configuration, so the centre is unsourced and the band spans those two statements (General_Research rc-612).  9 for "
                 "9 to Dec 2025, including Chandrayaan-3 and two OneWeb batches. "
                 "The human-rated HLVM3 for Gaganyaan has NOT yet flown crew; "
                 "earlier versions of this row said it was human-rated.",
    },
    {
        "name":                          "PSLV-XL",
        "operator":                      "ISRO",
        "country":                       "India",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "solid",
        "first_flight_year":             2008,
        "payload_leo_kg":                 3_800,
        "payload_gto_kg_low":             1_300,
        "payload_gto_kg_high":            1_425,    # sub-GTO
        "payload_escape_kg":                  0,
        "list_price_usd_high":       31_000_000,
        "list_price_usd_low":        16_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: ISRO / NSIL, ₹130-200 crore ($16-24M, 2023) cost and "
                 "~$31M commercial.  Escape is 0: Chandrayaan-1 and the Mars "
                 "Orbiter Mission were both put into elongated EARTH orbits and "
                 "raised themselves, so the 1,100 kg escape figure this row used "
                 "to carry was not a PSLV capability.  ISRO's mission pages: "
                 "C61 (May 2025) was normal to the second stage, with an "
                 "observation in the third, and the mission was not "
                 "accomplished; C62 (Jan 2026) had an anomaly at the end of the "
                 "third stage, with detailed analysis started.",
    },
    {
        "name":                          "GSLV Mk II",
        "operator":                      "ISRO",
        "country":                       "India",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "solid",
        "first_flight_year":             2010,
        "payload_leo_kg":                 6_000,
        "payload_gto_kg_low":             2_250,
        "payload_gto_kg_high":            2_500,
        "payload_escape_kg":             np.nan,
        "list_price_usd":            47_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — $47M.  Payload: ISRO's vehicle page, "
                 "whose GTO figure is this band's low end; the high end is not "
                 "in ISRO's specification.  ISRO's manifest: 19 launches to Sep "
                 "2026, 4 marked unsuccessful.  Solid core "
                 "with hypergolic strap-ons and an Indian cryogenic upper stage. "
                 "Flew NISAR.  Mostly Indian government payloads.",
    },
    {
        "name":                          "SSLV",
        "operator":                      "ISRO / HAL",
        "country":                       "India",
        "status":                        "operational",
        "availability":                  "open",
        "core_propellant":               "solid",
        "first_flight_year":             2022,
        "payload_leo_kg":                   500,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":        4_000_000,
        "list_price_usd_low":         3_500_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: ISRO, Rs 30-35 crore (~$3.5-4M) per launch.  Only 'around Rs 30 crore' is traced, to former chairman K. Sivan in 2019 (Indian Express, 27 Jan 2022); the Rs 35 crore end, the conversion and the 2026 treatment have no recorded source, and ISRO's Rs 169.07 crore (Rajya Sabha) covers development and three demonstration flights, not a launch (General_Research rc-553).  First "
                 "flight (Aug 2022) failed to reach a usable orbit.  Production "
                 "and operations transferred to HAL from 2025.",
    },
    {
        "name":                          "Nuri (KSLV-II)",
        "operator":                      "KARI / Hanwha Aerospace",
        "country":                       "South Korea",
        "status":                        "operational",
        "availability":                  "government_only",
        "core_propellant":               "kerolox",
        "first_flight_year":             2021,
        "payload_leo_kg":                 3_300,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       45_000_000,
        "list_price_usd_low":        30_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — 3.3 t to 200 km, 1.9 t to 700 km SSO, an "
                 "altitude KARI never quotes: its pages give a 1.5 t class "
                 "satellite to 600-800 km, about $24,500/kg at this price; "
                 "launch cost 'estimated around $30M', the band's low end, with "
                 "room above it for an unpriced government vehicle.  First flight failed (2021); "
                 "three successes since, the latest Nov 2025.  The ~$30M is an SBS estimate of Oct 2021, not escalated, and $45M is a judgement for an unpriced government vehicle: a scenario band (General_Research rc-506).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OPERATIONAL — CHINA.  Chinese launch pricing is not published: every
    # price here is an estimate unless its notes say otherwise, and every one
    # is `restricted`, because ITAR bars US-controlled components from them.
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Long March 2C",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "hypergolic",
        "first_flight_year":             1982,
        "payload_leo_kg":                 3_850,
        "payload_gto_kg":                 1_250,    # 2C/SM
        "payload_escape_kg":                  0,
        "list_price_usd_high":       35_000_000,
        "list_price_usd_low":        25_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: LEO 3,850 kg is CASC's Long March 2C page (2015-09-15), which states no altitude and no GTO figure (it gives 1,900 kg to 600 km SSO); the 1,250 kg GTO stays Wikipedia's (General_Research rc-717).  Price estimated against the $30M "
                 "Long March 2D.  88 launches, 1 failure, 1 partial (to Aug "
                 "2026).  The 2D proxy is an analogy, not a sourced price, and the 2D's own $30M is under review (rc-315); $25M-$35M is a scenario band around it (General_Research rc-476).",
    },
    {
        "name":                          "Long March 2D",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "hypergolic",
        "first_flight_year":             1992,
        "payload_leo_kg":                 3_500,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":            30_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — $30M.  Payload: 3,500 kg to 200 km LEO, FAA AST's 2018 Compendium fact sheet; CNSA's 2017 page gives 4,000 kg to an unstated near-Earth orbit and CGWIC 1,300 kg to 645 km SSO, which are not the same rating (General_Research rc-719).  ~100 launches.  LEO/SSO only.  Comparator: customer-reported batch service fees of RMB 81.0-85.9M in 2020-2022, transaction prices with their own scope and date, not a replacement (General_Research rc-315).",
    },
    {
        "name":                          "Long March 3B/E",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "hypergolic",
        "first_flight_year":             2007,
        "payload_leo_kg":                11_500,
        "payload_gto_kg":                 5_500,
        "payload_escape_kg":              3_780,    # Chang'e-3 TLI mass
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        50_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — $50-70M.  China's GTO workhorse, 112+ "
                 "successes, 96.5% success rate.  Escape is Chang'e-3's ~3.8 t "
                 "sent to TLI, a flown figure rather than a rating.  Comparator: disclosed rocket fees of RMB 260-290M plus RMB 115M monitoring and control per mission; whether this row is rocket-only or bundled is unresolved, so it stays (General_Research rc-316).",
    },
    {
        "name":                          "Long March 4C",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "hypergolic",
        "first_flight_year":             2006,
        "payload_leo_kg":                 4_200,
        "payload_gto_kg":                 1_500,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       50_000_000,
        "list_price_usd_low":        30_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia's Long March 4C article for LEO and GTO, "
                 "resting on one skyrocket.de snapshot of Apr 2008; CASC states "
                 "only 2.8 t to 800 km sun-synchronous (2015) and 3 t to 700 km "
                 "SSO (Apr 2026).  Price estimated against the "
                 "sister Long March 4B's $50M (2006).  ~59 launches.  The 4B's $50M (2006) has no recorded source or inflation step, and the 4B-to-4C analogy is a judgement; $30M-$50M is a scenario band (General_Research rc-505).",
    },
    {
        "name":                          "Long March 5",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2016,
        "payload_leo_kg":                25_000,
        "payload_gto_kg":                14_000,
        "payload_escape_kg_low":          8_200,    # Chang'e-5 TLI
        "payload_escape_kg_high":         9_400,    # rated TLI
        "list_price_usd_high":      160_000_000,
        "list_price_usd_low":       110_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia / China-in-Space — payload masses "
                 "authoritative; ~$160M is Wikipedia's estimate and the high "
                 "end, against the $110M this row used to carry.  That $110M low end has no source and no priced comparator is named; FAA AST's 2018 fact sheet gives the price as 'Undisclosed'.  The band is a SCENARIO, and whether it is a vehicle cost or a launch-service price is not stated (General_Research rc-592).  The State "
                 "Council Information Office gives Long March 5 25 t to LEO or "
                 "14 t to GTO (2018), and the 5B 22 t to LEO (2020).  "
                 "Chang'e-5 and Tianwen-1 heritage (Mars transfer "
                 "~6 t).  17 of 18 successful.",
    },
    {
        "name":                          "Long March 6A",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2022,
        "payload_leo_kg":                 8_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       60_000_000,
        "list_price_usd_low":        35_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia payloads (8 t LEO, 6.5 t 500 km SSO); CASC "
                 "states only not less than 4 t to 700 km SSO.  Price "
                 "estimated.  26 for 26 to Jul 2026, but its upper stage has "
                 "broken up in orbit (Nov 2022 and Mar, Jul and Aug 2024), the "
                 "Nov 2022 one into 781 catalogued pieces, 722 still on orbit "
                 "in June 2023 (NASA ODQN 27-3, Table 1).  SCENARIO BAND: no source or calculation gives $35M-$60M; SAST has published no list price (General_Research rc-499).",
    },
    {
        "name":                          "Long March 7",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "government_only",
        "core_propellant":               "kerolox",
        "first_flight_year":             2016,
        "payload_leo_kg":                13_500,
        "payload_gto_kg":                 7_000,    # the three-stage 7A
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        50_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CALT via China Daily, 13.5 t to LEO (Jul 2025) and 7 t "
                 "to GTO (Aug 2026); Wikipedia alone gives the orbit, 200-400 km "
                 "/ 42 deg; price estimated. "
                 "The LEO figure is the two-stage 7, which flies Tianzhou cargo "
                 "to the Chinese station; the GTO figure is the three-stage 7A "
                 "(2 failures in 18).  The 4,000 kg escape figure this row used "
                 "to carry had no source.  SCENARIO BAND: no source or calculation gives $50M-$70M; the CALT payload figures do not bear on it (General_Research rc-474).",
    },
    {
        "name":                          "Long March 8A",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2025,
        "payload_leo_kg":                 7_000,
        "payload_gto_kg":                 3_500,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        40_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CALT via the State Council Information Office, about "
                 "7 t to LEO; Wikipedia's per-variant row gives the same 7,000 "
                 "kg, to 700 km SSO.  The 10 t this row carried until 0.15.0 is "
                 "in neither, and Wikipedia's 8,100 kg infobox figure is the "
                 "base CZ-8.  The GTO figure has no current source: 3,500 kg is a secondary catalogue's (Next Spaceflight), with no variant-matched primary basis; CASC gives no CZ-8A GTO figure, and the 2.8 t a CNSA-hosted report gives is the base CZ-8's.  It is a SCENARIO proxy (General_Research rc-703).  Price "
                 "estimated.  11 flights since "
                 "Feb 2025, all successful, mostly constellation deployment from "
                 "Hainan commercial pads.  SCENARIO BAND: no source or calculation gives $40M-$70M.  The eXTP launch-service budget, RMB 245.2M (about $36M), names no variant and is a budget, not a price (General_Research rc-503).",
    },
    {
        "name":                          "Long March 12",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2024,
        "payload_leo_kg_low":            10_000,    # 300 km
        "payload_leo_kg_high":           12_000,    # 200 km
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       80_000_000,
        "list_price_usd_low":        50_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "LEO: the low end is SAST's design target (Straits Times, Feb "
                 "2024); the high end is Xinhua's 'no less than 12 tonnes' (Dec "
                 "2024), an official floor, so the band's top understates it.  "
                 "Price estimated.  8 for 8, all "
                 "Guowang deployments.  Reusable 12A and 12B variants first flew "
                 "Dec 2025 and Jun 2026 and are not yet listed.  Comparator: Guangzhou Daily reports a quote below RMB 20,000/kg, a different price scale at 11 t, with no stated basis, so the estimate stays (General_Research rc-318).",
    },
    {
        "name":                          "Long March 10B",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "reusability":                   "first_stage",
        "core_propellant":               "kerolox",
        "first_flight_year":             2026,
        "payload_leo_kg":                16_000,    # 200 km
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        40_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CNSA (2026-07-10) — about 16 t to 200 km in the "
                 "reusable configuration; CASC's Chen Muye (CCTV interview, "
                 "2026-07-10) gives 16 t to 200 km and 11 t to 900 km at 50 deg, "
                 "both with first-stage recovery.  Each is a configuration-"
                 "specific rating; the row carries the 200 km one "
                 "(General_Research rc-882).  One flight (Jul 2026), which CNSA "
                 "reports reached its planned orbit with the first stage "
                 "recovered, China's "
                 "first controlled recovery of an orbital first stage.  One "
                 "flight is a thin record for 'operational'; read the TRL as "
                 "flown, not proven.  Price estimated.  SCENARIO BAND: no source or calculation gives $40M-$70M.  Xinhua (Jul 2026) says reuse lowers cost but gives no price (General_Research rc-487).",
    },
    {
        "name":                          "Kuaizhou-1A",
        "operator":                      "ExPace (CASIC)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2017,
        "payload_leo_kg_low":               300,
        "payload_leo_kg_high":              400,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":        8_000_000,
        "list_price_usd_low":         6_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — ~$20,000/kg, i.e. $6-8M across the "
                 "300-400 kg payload range.  The operator states 300 kg LEO and "
                 "200 kg SSO (China Daily, Oct 2021; the Gansu bureau's report "
                 "says under 300 kg), the band's floor; its 400 kg ceiling is "
                 "Wikipedia's alone.  Road-mobile solid.  2 failures "
                 "(2020, 2021).",
    },
    {
        "name":                          "Kuaizhou-11",
        "operator":                      "ExPace (CASIC)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2020,
        "payload_leo_kg":                 1_500,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       15_000_000,
        "list_price_usd_low":        10_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Maiden flight failed (Jul 2020).  The $12.2M headline is the "
                 "geometric centre of a $10M-$15M band, so $8,133/kg on 1,500 "
                 "kg, and it is read as a quote under a ceiling (owner's "
                 "decision, General_Research rc-202): Xinhua (2018, republished "
                 "by CNSA, para. 3) reported KZ-11 'quoted below US$10,000' per "
                 "kg, which at 1.5 t is the $15M top and which $8,133/kg sits "
                 "under.  The top also matches the FAA AST 2017 compendium's "
                 "'$15M est' for a planned 2017 first launch, a preflight "
                 "estimate and not a transaction.  The $10M low end has no "
                 "source of its own.  Later reports bracket it: no more than $6M "
                 "a launch (Beijing Business Daily, 2023), below $6,000/kg for "
                 "bulk orders (chief designer, Hubei Daily, 2022), and a $28.3M "
                 "listing with no stated basis (Next Spaceflight, 2026); none "
                 "is a confirmed contract price.",
    },
    {
        "name":                          "Ceres-1",
        "operator":                      "Galactic Energy",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2020,
        "payload_leo_kg":                   400,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":             4_500_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — $4.5M; 400 kg LEO, 300 kg 500 km SSO.  The $4.5M has no citation in Wikipedia's infobox and no dollar year; before first flight Galactic Energy's CEO quoted a flat $4M (IEEE Spectrum) (General_Research rc-614).  Galactic Energy's product page now lists 420 kg LEO with no altitude or date, and whether the 400 kg is Ceres-1 or 1S is not recorded (General_Research rc-613).  23 "
                 "launches, 2 failures, to Jan 2026.  A sea-launched 1S variant "
                 "also flies.",
    },
    {
        "name":                          "Gravity-1",
        "operator":                      "Orienspace",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2024,
        "payload_leo_kg":                 6_500,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":            39_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — ~$39M.  Payload: Orienspace's product "
                 "page, 6.5 t LEO and 4.2 t 500 km SSO; Wikipedia gives the LEO "
                 "figure at 200 km.  The "
                 "largest all-solid launcher flying; sea-launched.  4 for 4 to "
                 "Sep 2026.  Comparator: Orienspace's dedicated-charter quote of RMB 30,000/kg is $27.45M at 6,500 kg and the 2025-10-10 PBOC rate, 29.6% below this row; orbit, utilisation and date are not reconciled, so it stays (General_Research rc-317).",
    },
    {
        "name":                          "Kinetica-1",
        "operator":                      "CAS Space",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2022,
        "payload_leo_kg":                 2_000,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       15_000_000,
        "list_price_usd_low":         8_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CAS Space's product page and gov.cn, 2 t LEO and 1.5 "
                 "t to 500 km SSO, as Wikipedia gives them; price "
                 "estimated.  16 launches, 1 failure (Dec 2024, third stage).  SCENARIO BAND: no source or calculation gives $8M-$15M; CAS Space publishes payloads, not a price (General_Research rc-504).",
    },
    {
        "name":                          "Kinetica-2",
        "operator":                      "CAS Space",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2026,
        "payload_leo_kg":                12_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd":            50_000_000,
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CAS Space's Yang Haoliang in Cailianshe, 31 Mar 2026: "
                 "a non-recoverable launch COST of 30,000 yuan/kg, i.e. ~¥360M or "
                 "~$50M for the full 12 t, not a price; TMTPost puts common "
                 "Chinese quotes at 50,000-100,000 yuan/kg.  12 t is to 200 km, "
                 "and 8 t to 500 km SSO.  One flight (Mar 2026), carrying a "
                 "Qingzhou cargo-vessel prototype.  First-stage recovery is "
                 "planned from 2027; flies expendable today.",
    },
    {
        "name":                          "Jielong-3",
        "operator":                      "China Rocket (CALT)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "solid",
        "first_flight_year":             2022,
        "payload_leo_kg":                 1_600,    # 500 km SSO; no LEO figure published
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       20_000_000,
        "list_price_usd_low":        10_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia's infobox, 1,600 kg to LEO with no altitude, the payload here.  The official rating is 1,500 kg to 500 km SSO (CASC, 2026-04-11; Xinhua, 2021), and neither gives a LEO figure, so the 1,600 kg rests on Wikipedia alone (General_Research rc-715).  "
                 "Sea-launched solid; "
                 "12 for 12.  Price estimated.  Comparator: Xinhua (2021) reports a $10,000/kg unit-cost target for 1.5 t to 500 km SSO, ~$15M a flight, a target rather than a selling price (General_Research rc-415).",
    },
    {
        "name":                          "Zhuque-2E",
        "operator":                      "LandSpace (China)",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "methalox",
        "first_flight_year":             2024,
        "payload_leo_kg":                 6_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       35_000_000,
        "list_price_usd_low":        20_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: LandSpace's ZQ-2E product page, 6,000 kg to 200 km LEO and 4,000 kg to 500 km SSO for the 55 m / 264 t baseline; its Y5 release (2026-05-14) gives 6 t LEO and 4 t to 500 km SSO for the stretched 55.9 m / 267 t vehicle, with no LEO altitude (General_Research rc-714).  Price estimated.  SCENARIO BAND: no source or calculation gives $20M-$35M; Carrier Space lists it 'Price on request' (General_Research rc-547).  Zhuque-2 family: 9 launches, 2 failures, the "
                 "latest failure a 2E in Aug 2025 (second-stage voltage fault), "
                 "and a sixth 2E flew in Sep 2026 (China Daily, 2025 and 2026).  The "
                 "first methalox rocket to reach orbit (2023).",
    },
    {
        "name":                          "Zhuque-3",
        "operator":                      "LandSpace (China)",
        "country":                       "China",
        "status":                        "operational",    # promoted v1.16.0: 2 of 2 to orbit
        "availability":                  "restricted",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             2025,
        "payload_leo_kg":                 8_000,    # reusable, downrange landing
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       50_000_000,
        "list_price_usd_low":        25_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — ZQ-3 lifts 8 t reusable (downrange "
                 "landing) or 11.8 t expendable; this row is the reusable mode, "
                 "and at 11.8 t the same price is about $3,000/kg.  Until "
                 "v1.16.0 it carried 21 t / 18.3 t, which Wikipedia gives to an "
                 "enlarged ZQ-3E, though LandSpace's own release gives 21.3 t / "
                 "18.3 t to the 76.6 m ZQ-3, and the vehicle that flew stood "
                 "66.1 m (Global Times, Dec 2025).  Flights Dec 2025 (orbit, "
                 "landing failed) and Aug 2026 (orbit, first landing, stage "
                 "toppled afterwards).  Price estimated; LandSpace has not published one.  SCENARIO BAND: no source or calculation gives $25M-$50M (General_Research rc-548).  LandSpace's current product page gives, to 450 km LEO, 12.5 t with return-site recovery, 18.3 t downrange and 21.3 t expendable, and does not explain the 8 t, which may be an earlier configuration; the 8 t stays until a version and recovery mode are matched (General_Research rc-611).",
    },
    {
        "name":                          "Pallas-1",
        "operator":                      "Galactic Energy",
        "country":                       "China",
        "status":                        "operational",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2026,
        "payload_leo_kg":                 5_000,    # LEO, no altitude (guide Table 1)
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       40_000_000,
        "list_price_usd_low":        20_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Galactic Energy, Pallas 1 User's Guide V2023.1, Table 1 — 5 t to LEO for the two-stage design, with no altitude beside it; the 400 km this row once gave it is not in the guide.  The guide's site tables give 700 km SSO as 1,610 kg from Wenchang and 1,961 kg from Jiuquan (Tables 2-3); the 3 t to 700 km SSO in Wikipedia matches neither and has no primary configuration.  These are 2023 preflight projections, not ratings of the vehicle that flew in Sep 2026 (General_Research rc-907).  Galactic Energy gives only a general 5-7 t LEO capability (2026-09-02 release) and 7 t to LEO with the optional Eros stage (product page), a separate configuration (General_Research rc-713).  One "
                 "flight, 1 Sep 2026, successful, boilerplate payload, no "
                 "recovery attempted.  Designed for first-stage reuse but has "
                 "only flown expendable, so it is listed as flown.  Price "
                 "estimated.  SCENARIO BAND: no source or calculation gives $20M-$40M, an expendable flight assumed.  Galactic Energy states reuse targets, and that recovery is two thirds of cost, but no price (General_Research rc-475).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # RETIRED, flew, will not fly again.  Kept for the same reason mercury ion
    # is kept in the propellant table: so that a historical $/kg figure found
    # elsewhere can be identified as unavailable rather than as an oversight.
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Delta IV Heavy",
        "operator":                      "ULA",
        "country":                       "USA",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2004,
        "payload_leo_kg":                28_790,
        "payload_gto_kg":                14_220,
        "payload_escape_kg":             10_000,
        "list_price_usd":           440_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Last flight April 2024 (NROL-70).  Hydrolox, three cores, and "
                 "the launcher that sent Parker Solar Probe to the highest "
                 "departure energy ever flown.  Replaced by Vulcan.  LEO "
                 "payload 28,790 kg to 200 km / 28.5 deg (Zapata 2017, NASA, "
                 "'State of Play', p16).  The $440M price has no recorded "
                 "source.  The one registered price is the same chart's Delta "
                 "IV Heavy for the NRO: $336M (2017 dollars) for the launch "
                 "service plus its share of the EELV Launch Capability (ELC) "
                 "contract, the yearly ELC amount divided evenly over DoD-only "
                 "launches.  At the CPI-U factor used for Pegasus XL (Dec 2017 "
                 "to Aug 2026, x1.3484) that is $453M, 3% above this row.",
    },
    {
        "name":                          "H-IIA 204",
        "operator":                      "MHI / JAXA",
        "country":                       "Japan",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2006,
        "payload_leo_kg":                15_000,
        "payload_gto_kg":                 6_000,
        "payload_escape_kg":              3_600,
        "list_price_usd_high":       75_000_000,
        "list_price_usd_low":        62_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Price: 9.3 billion yen for F4 (JAXA) at the World Bank's 2025 "
                 "rate of 149.66 yen/$ is $62.1M, the low end, and the "
                 "programme's ~10 billion yen is $66.8M at the same rate; the "
                 "high end is The Space Review's 'about $75 million' (Mar 2023). "
                 "The standard type's cost, so a floor for the 204.  Until 0.15.0 "
                 "this row carried $90M, which reconciles only below 111 yen/$.  "
                 "H-IIA's last flight was F50, June 2025 (GOSAT-GW): 50 flights "
                 "and one failure (F6, 2003).  Launched Hayabusa2 — the most "
                 "relevant flight heritage in this entire table to what this "
                 "pipeline models.  Succeeded by H3.",
    },
    {
        "name":                          "Pegasus XL",
        "operator":                      "Northrop Grumman",
        "country":                       "USA",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "solid",
        "first_flight_year":             1994,
        "payload_leo_kg_low":               443,
        "payload_leo_kg_high":              450,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_low":        54_000_000,    # $40M (2017) list, CPI-U
        "list_price_usd_high":       76_000_000,    # NASA LSP ICON, $56M (2017), CPI-U
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Air-launched from an L-1011.  Low end: a $40M (2017) list "
                 "price, whose own source is not recorded, carried to 2026 "
                 "dollars by CPI-U (Dec 2017 to Aug 2026, x1.3484): $54M.  "
                 "High end: what NASA's Launch Services Program paid for ICON, "
                 "$56M (2017) for a 443 kg LEO capacity (Zapata 2017, 'State of "
                 "Play', p16), at the same factor: $76M.  That is a government "
                 "full-service price, which the band now spans by decision.  "
                 "Until 0.6.0 the 2017 figure stood unescalated; until 0.7.0 "
                 "the row carried the list price alone.  Final flight Jul "
                 "2026, the Swift reboost mission.  46 flights, 3 failures and "
                 "2 partial.  The price per kilogram is why nobody asks for it "
                 "any more.",
    },
    {
        "name":                          "Ariane 5 ECA",
        "operator":                      "Arianespace / ESA",
        "country":                       "Europe",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "hydrolox",
        "first_flight_year":             2002,
        "payload_leo_kg":                20_000,
        "payload_gto_kg_low":            10_500,
        "payload_gto_kg_high":           10_865,    # record, 2016
        "payload_escape_kg":              6_100,    # JWST to Sun-Earth L2
        "list_price_usd_high":      220_000_000,
        "list_price_usd_low":       165_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Last flight Jul 2023.  Usually flew two GTO satellites at "
                 "once, so its per-customer price was lower than the €150-190M "
                 "vehicle cost this band brackets.  Launched JWST (~6.2 t, near "
                 "C3=0).  The band is a vehicle cost, not a per-customer service price, and no recorded exchange rate or inflation step takes the euro figures to its dollars.  ESA's 2003 figures, a EUR 170M launch service and EUR 129M paid for ATV's launch, are for the Ariane 5 ES in 2003 conditions (General_Research rc-478).",
    },
    {
        "name":                          "Vega",
        "operator":                      "Avio / ESA",
        "country":                       "Europe",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "solid",
        "first_flight_year":             2012,
        "payload_leo_kg":                 1_500,    # 700 km SSO-class
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":     int(round(32_000_000 * _USD_PER_EUR, -5)),
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "The original Vega, replaced by Vega C; last flight Sep 2024. "
                 "~€32M.  Two failures in its last four years (VV15, VV17).",
    },
    {
        "name":                          "Space Shuttle",
        "operator":                      "NASA",
        "country":                       "USA",
        "status":                        "retired",
        "availability":                  "unavailable",
        "reusability":                   "partial",
        "core_propellant":               "hydrolox",
        "first_flight_year":             1981,
        "payload_leo_kg_low":            24_400,
        "payload_leo_kg_high":           27_500,    # 204 km, 28.5 deg
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":              2_380,    # Galileo on IUS
        "list_price_usd_high":    2_100_000_000,
        "list_price_usd_low":       450_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Retired 2011.  Whole-programme cost per flight was ~$1.5B in "
                 "2011 dollars (Pielke & Byerly, Nature 472:38, 2011; NASA "
                 "OIG IG-24-001 independently puts it at ~$1.45B a launch) — "
                 "the source of the famous "
                 "$54,500/kg — carried to 2026 dollars (~x1.44) as the "
                 "high end; the marginal cost of one more flight, ~$450M, is "
                 "the low end.  Mixed dollar years on purpose: the band is "
                 "what a reader might have been quoted.  Two orbiters lost in "
                 "135 flights.  Escape is Galileo on an IUS upper stage.  The band is a deliberately mixed-boundary illustrative interval, not a price: a marginal cost at the low end, a whole-programme cost per flight escalated at the high end, and $972M their geometric midpoint (the root of 450 x 2,100).  reference_year 2026 is the row's vintage, not a dollar year shared by both ends, and the CPI series and dates behind the ~x1.44 are not recorded (General_Research rc-578).",
    },
    {
        "name":                          "Saturn V",
        "operator":                      "NASA",
        "country":                       "USA",
        "status":                        "retired",
        "availability":                  "unavailable",
        "core_propellant":               "kerolox",
        "first_flight_year":             1967,
        "payload_leo_kg_low":           118_000,
        "payload_leo_kg_high":          140_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg_low":         43_500,
        "payload_escape_kg_high":        48_600,    # Apollo 17 spacecraft, AS-512 Table 16-7
        "list_price_usd_high":    1_550_000_000,
        "list_price_usd_low":     1_230_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Last flight 1973 (Skylab).  ~$185M per vehicle in 1969-73 "
                 "dollars, carried to 2026 dollars; the low end is the "
                 "frequently-quoted 2020-dollar figure.  Excludes the "
                 "programme's development cost, which was most of it.  LEO: "
                 "285,000 lb (129,274 kg) in the Apollo 8 press kit is the "
                 "headline, 262,000 lb (118.8 t) in Sumrall et al. 2009 the low "
                 "end, and the 140 t high end is an engineering tolerance that "
                 "no NASA document states; the heaviest payload delivered was "
                 "Skylab, about 77 t.  Escape is a lunar-transfer band in an escape "
                 "column, not C3=0: 43,500 kg is NASA's general figure to the "
                 "Moon (What Was the Saturn V?), and 48,600 kg rounds Apollo "
                 "17's 48,609 kg spacecraft mass at S-IVB second cutoff "
                 "(AS-512 flight evaluation, NASA TM X-69534, Table 16-7), "
                 "which leaves out the 2,027 kg instrument unit and 15,074 kg "
                 "S-IVB sent along; SP-4029 (p. 307) gives 46,796 kg after "
                 "transposition and docking (General_Research rc-1022).  The only vehicle before SLS to send people beyond "
                 "LEO.",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # DEVELOPMENT: announced, hardware in test, not yet flown to orbit.
    # Gated out of Module 4 by operational_vehicles_only.
    # Prices are targets, and launch-vehicle targets are optimistic by
    # construction; the target is the optimistic end of each band, never the
    # whole of it, and the headline is the band's centre.
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "Starship (projected)",
        "operator":                      "SpaceX",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "full",
        "core_propellant":               "methalox",
        "first_flight_year":             2023,
        "trl":                           6,
        # v1.9.0: the escape figure below assumes orbital refuelling.  SpaceX
        # has said ~8 flights to refill a ship in LEO and NASA has said ~16 for
        # a lunar lander; 12 is the centre, and it is the value the storage
        # table's depot row carries for the same quantity.
        "tanker_flights_for_escape":     12,
        "payload_leo_kg_low":            35_000,    # what Block 2 reached in practice
        "payload_leo_kg_high":          100_000,    # Block 3 reusable target
        "payload_gto_kg_low":             7_000,    # 21 t scaled to the 35 t LEO floor
        "payload_gto_kg_high":           21_000,    # SpaceX single-launch figure
        "payload_escape_kg":             27_000,    # WITH orbital refueling
        "list_price_usd_high":      100_000_000,    # SpaceX, expendable
        "list_price_usd_low":        90_000_000,    # Voyager 424B4 prospectus, Jun 2025
        "price_basis":                   "contract",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Voyager Technologies final prospectus (Form 424B4, "
                 "Jun 2025), Commitments and Contingencies: a commitment for "
                 "ONE Starship launch for Starlab at $90.0M, as of Dec 31 2024 "
                 "and Mar 31 2025 (cancelling for convenience owes the "
                 "provider $13.5M).  Voyager's FY2025 10-K names the contract "
                 "but states no price, and until 0.6.1 this note cited it as a "
                 "2026 contract.  SpaceX's own $100M expendable figure is the "
                 "high end.  NOT YET ORBITAL: 13 test flights to Jul 2026, 8 "
                 "successful, all suborbital by design.  Block 2 was built for "
                 "100 t and fell to ~35 t, which is the low end; the V3 target "
                 "of 100 t is the high end.  GTO scales SpaceX's 21 t by the "
                 "same 35%.  CAVEAT: escape payload (27 t) > GTO only because it "
                 "assumes orbital refueling; tanker_flights_for_escape carries "
                 "the 12 flights (8-16 quoted), and 12 x ~$95M is the cost "
                 "that caveat is about.  Since this note: Flight 14 (2026-09-28) was SpaceX's first orbital Starship flight, reported to deliver 26 Starlink V3 satellites, and on 2026-11-07 NASA selected Starship to launch cislunar communications satellites in 2028.  Status stays development and the price a projection (General_Research rc-339).",
    },
    {
        "name":                          "New Glenn 9x4",
        "operator":                      "Blue Origin",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           5,
        "payload_leo_kg":                70_000,    # ">70 t"
        "payload_gto_kg":                np.nan,    # only a GSO figure (>14 t) is published
        "payload_escape_kg":             20_000,    # TLI, ">20 t"
        "list_price_usd_high":      250_000_000,
        "list_price_usd_low":       150_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Blue Origin, blueorigin.com/new-glenn/9x4: 70 t LEO, "
                 "14 t direct to GSO, 20 t TLI, nine booster "
                 "engines, four upper-stage engines, 8.7 m fairing.  No price "
                 "published; $150-250M is an estimate.  GTO is NaN because "
                 "only a direct-to-GSO figure (>14 t) has been given, which is "
                 "a different and much harder orbit.  The $150-250M band and "
                 "its $194M centre are a SCENARIO with no derivation, dollar "
                 "year or price boundary, and are not built from the 7x2 row's "
                 "reported range; Blue Origin's 9x4 page offers only a sales "
                 "contact (General_Research rc-520).",
    },
    {
        "name":                          "Neutron",
        "operator":                      "Rocket Lab",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           6,
        "payload_leo_kg":                13_000,    # reusable; 15,000 expendable
        "payload_gto_kg":                 1_500,
        "payload_escape_kg_low":          1_000,
        "payload_escape_kg_high":         1_500,    # Mars / Venus, Rocket Lab
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        70_000_000,
        "price_basis":                   "published",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Rocket Lab's 9 Nov 2026 investor release puts the base launch price at $70M, up from $55M, and reports Q3 2026 missions sold at $70M; it gives no lower bound, so the band has zero width.  Until data contract 1.30.0 the row carried the earlier ~$50-55M target, centre $52.4M (General_Research rc-618).  13 t LEO reusable.  Methalox, "
                 "captive fairing, first-stage return.  First flight has slipped "
                 "from 2024 to NET Q4 2026 (a stage-1 tank failed in test Jan "
                 "2026).  Beyond-LEO capability is thin: the upper stage is "
                 "sized for constellation work.  Rocket Lab's 2026-10-14 guidance moves the first launch to 2027, company guidance with no quarter given (General_Research rc-340).",
    },
    {
        "name":                          "Terran R",
        "operator":                      "Relativity Space",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           5,
        "payload_leo_kg":                23_500,    # reusable first stage
        "payload_gto_kg":                 5_500,
        "payload_escape_kg":              4_000,
        "list_price_usd_high":       70_000_000,
        "list_price_usd_low":        55_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Relativity, relativityspace.com/terran-r: 23.5 t LEO "
                 "and 5.5 t GTO with downrange landing, 33.5 t LEO expendable; "
                 "$55M per Wikipedia, from Manhattan Venture Partners (30 Nov 2023: 'expected to cost $55 million').  The $70M high end and any 2026 adjustment have no source; the $62M centre is the band's geometric mean, so the band above $55M is a SCENARIO (General_Research rc-616).  Until v1.16.0 this row paired "
                 "the 33.5 t EXPENDABLE figure with a reusable price.  NET late "
                 "2026.  Escape is the older published figure, not re-stated "
                 "for the reusable config.",
    },
    {
        "name":                          "Nova",
        "operator":                      "Stoke Space",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "full",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           5,
        "payload_leo_kg":                 3_000,    # fully reusable; 7,000 expendable
        "payload_gto_kg":                   720,
        "payload_escape_kg":                480,
        "list_price_usd_high":       30_000_000,
        "list_price_usd_low":        20_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Stoke Space via Wikipedia — 3 t fully reusable, 7 t "
                 "expendable; the 5 t this row carried until v1.16.0 was not a "
                 "fully-reusable figure.  Those are the Pathfinder demonstrator; "
                 "Nova Block 2 is up to 15 t fully reusable, 23 t expendable and "
                 "4 t to GTO (stokespace.com/nova-block-2).  Stoke publishes no "
                 "price or escape figure: the price is a SCENARIO, with no source or calculation behind $20M-$30M, for the 3 t Pathfinder configuration (General_Research rc-551), and GTO / "
                 "escape here are the old 1,200 / 800 kg scaled by 3/5.  The only "
                 "vehicle here besides Starship designed for FULL reuse, "
                 "including a regeneratively cooled upper-stage heat shield.",
    },
    {
        "name":                          "Eclipse (MLV)",
        "operator":                      "Firefly / Northrop Grumman",
        "country":                       "USA",
        "status":                        "development",
        "availability":                  "open",
        "reusability":                   "first_stage",
        "core_propellant":               "kerolox",   # LOX / RP-1, data sheet p. 2
        "first_flight_year":             None,
        "trl":                           5,
        "payload_leo_kg":                16_300,
        "payload_gto_kg":                 3_200,
        "payload_escape_kg_low":          2_000,    # scenario bound, no source
        "payload_escape_kg_high":         2_300,    # TLI design rating, data sheet p. 2
        "list_price_usd":            80_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Firefly, fireflyspace.com/eclipse: 16,300 kg LEO, "
                 "3,200 kg GTO, 59 m overall.  Formerly MLV; renamed May 2025. "
                 "Kerolox, LOX / RP-1, per Firefly's propulsion block and the "
                 "joint data sheet (p. 2); until data contract 1.29.0 this row "
                 "said methalox (General_Research rc-922).  "
                 "NET 2027, early flights expendable with reuse targeted by "
                 "the sixth.  No published price: $80M, with a zero-width band, is a SCENARIO with no source or calculation (General_Research rc-552).  Payloads: Northrop Grumman / Firefly data sheet DS18019_031726, p. 2, 16,300 kg to 200 km LEO, 3,200 kg GTO and 2,300 kg to TLI, each a design rating.  The escape band's 2,000 kg low end is a scenario bound with no source, so the 2,140 kg centre and its $37,383/kg are scenario figures; on the 2,300 kg TLI rating the same $80M is $34,783/kg (General_Research rc-923).",
    },
    {
        "name":                          "Tianlong-3",
        "operator":                      "Space Pioneer (China)",
        "country":                       "China",
        "status":                        "development",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2026,
        "trl":                           6,
        "payload_leo_kg":                17_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       45_000_000,
        "list_price_usd_low":        25_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Space Pioneer, TL-3 product page — 17-22 t LEO design range (no altitude printed) and 10-17 t to 500 km SSO, the ranges its 15 Sep 2025 release gives for the 72 m configuration.  17 t is the low end of the LEO range, kept as a conservative point; 17 t LEO and 14 t SSO is the older preflight pair (Suzhou Daily, 12 Jun 2024).  LEO altitude and recovery mode are unspecified.  At 22 t the scenario price would be $1,523/kg against $1,971/kg at 17 t (General_Research rc-925).  Price estimated.  SCENARIO BAND: no source or calculation gives $25M-$45M; Space Pioneer's product page gives capability and no price, and Carrier Space lists it 'Price on request' (General_Research rc-543).  Maiden flight, 3 Apr 2026, FAILED at about "
                 "T+189 s after a nominal first stage: separation at T+182.2 s, "
                 "second-stage ignition at T+185.9 s, then loss of control and "
                 "commanded termination (Space Pioneer's investigation "
                 "statement; China Daily).  A first stage also broke loose from its test stand "
                 "and flew in Jun 2024.  Reusable first stage intended.  The "
                 "GTO and escape figures this row carried had no source.",
    },
    {
        "name":                          "Long March 10",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "development",
        "availability":                  "government_only",
        "core_propellant":               "kerolox",
        "first_flight_year":             None,
        "trl":                           6,
        "payload_leo_kg":                70_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             27_000,    # TLI, crewed lunar architecture
        "list_price_usd_high":      300_000_000,
        "list_price_usd_low":       150_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CASC crewed-lunar-programme disclosures; price "
                 "estimated.  70 t LEO / 27 t TLI for a 2030 crewed lunar "
                 "landing.  The single-core 10A tested its escape system on a "
                 "suborbital flight (Feb 2026) and the 10B is flying (own row), "
                 "so the core hardware is real; the three-core vehicle has not "
                 "flown.  SCENARIO BAND: no source or calculation gives $150M-$300M for a vehicle that has not flown; CASC's disclosures give payloads only (General_Research rc-488).",
    },
    {
        "name":                          "Long March 9",
        "operator":                      "CASC (China)",
        "country":                       "China",
        "status":                        "development",
        "availability":                  "government_only",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           3,
        "payload_leo_kg":               150_000,
        "payload_gto_kg":                np.nan,
        "payload_escape_kg_low":         50_000,
        "payload_escape_kg_high":        54_000,    # TLI, 2023 design
        "list_price_usd_high":    1_000_000_000,
        "list_price_usd_low":       500_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: CASC roadmap presentations; the 2023 design is 150 t "
                 "LEO / 54 t TLI with a reusable 30-engine methalox first "
                 "stage, first flight planned for 2033.  TRL 3.  Price is a "
                 "guess, stated as one.  Present because it is the only "
                 "announced vehicle in the Starship class that is not Starship.  SCENARIO BAND: $500M-$1B has no derivation; it is a sensitivity range for a future vehicle in 2026 dollars, not a quote (General_Research rc-479).",
    },
    {
        "name":                          "Soyuz-5",
        "operator":                      "RKTs Progress / Roscosmos",
        "country":                       "Russia",
        "status":                        "development",
        "availability":                  "restricted",
        "core_propellant":               "kerolox",
        "first_flight_year":             2026,
        "trl":                           6,
        "payload_leo_kg_low":            15_500,
        "payload_leo_kg_high":           18_000,
        "payload_gto_kg":                 5_000,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       60_000_000,
        "list_price_usd_low":        40_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: Wikipedia — 18 t uncrewed / 15.5 t crewed-profile LEO, "
                 "5 t GTO; Roscosmos says up to 17 t to the support orbit "
                 "(Interfax, 2025), below this band's top, and gives no GTO "
                 "figure.  Zenit's successor.  First flight Apr 2026 was a "
                 "successful SUBORBITAL test with a mass simulator; not yet orbital.  Price estimated.  SCENARIO BAND: no source or calculation gives $40M-$60M (General_Research rc-550).",
    },
    {
        "name":                          "Epsilon S",
        "operator":                      "IHI Aerospace / JAXA",
        "country":                       "Japan",
        "status":                        "development",
        "availability":                  "open",
        "core_propellant":               "solid",
        "first_flight_year":             None,
        "trl":                           6,
        "payload_leo_kg":                 1_400,    # 500 km
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd_high":       38_000_000,
        "list_price_usd_low":        25_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: JAXA's mission requirement, 1,400 kg or more to 500 km at 31.1 deg (Epsilon S development status briefing, 2023-07-07, p. 5), a development requirement and not a service rating; IHI's launch-service page lists 1,200+ kg to that orbit and 600+ kg to 700 km "
                 "SSO, lower bounds (General_Research rc-716).  The new second-stage motor exploded in test twice (Jul "
                 "2023, Nov 2024); JAXA reverted to the Enhanced Epsilon stage, "
                 "first flight possibly late 2026.  The high end is the "
                 "original Epsilon's $38M, since the S has not beaten it yet.  SCENARIO BAND: no Epsilon S price is published.  The $25M low end matches NewSpace Index's 2024 chart point, which states no year or scope; the high end is the predecessor's price (FAA AST's 2016 compendium gives $39M), not an Epsilon S price (General_Research rc-477).",
    },
    {
        "name":                          "Hyperbola-3",
        "operator":                      "i-Space (China)",
        "country":                       "China",
        "status":                        "development",
        "availability":                  "restricted",
        "reusability":                   "first_stage",
        "core_propellant":               "methalox",
        "first_flight_year":             None,
        "trl":                           5,
        "payload_leo_kg":                 8_500,    # reusable; 13,400 expendable
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             np.nan,
        "list_price_usd_high":       60_000_000,
        "list_price_usd_low":        30_000_000,
        "price_basis":                   "estimate",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Source: i-Space via Wikipedia — 8.5 t reusable, 13.4 t "
                 "expendable; this row is the reusable mode, also the State "
                 "Council Information Office's figure, which gives the "
                 "expendable as 12.9 t.  At 13.4 t the same price is about "
                 "$3,160/kg.  Hop tests in 2023; orbital debut slipped from 2025.  Price estimated.  SCENARIO BAND: no source or calculation gives $30M-$60M (General_Research rc-549).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CANCELLED before flight.  A figure for it will still turn up in older
    # studies, so it is kept, marked, and gated like a concept.
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "SLS Block 1B (Cargo)",
        "operator":                      "NASA",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "core_propellant":               "hydrolox",
        "first_flight_year":             None,
        "trl":                           6,
        "payload_leo_kg":               105_000,    # Block 1B Cargo LEO (NASA SLS factsheet)
        "payload_gto_kg":                np.nan,
        "payload_escape_kg":             42_000,    # TLI (NASA Block 1B factsheet)
        "list_price_usd_high":    2_800_000_000,
        "list_price_usd_low":     2_500_000_000,
        "price_basis":                   "reported",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "CANCELLED along with the Exploration Upper Stage: announced "
                 "Feb 2026, and NASA's FY 2027 budget estimates (pp39-40) "
                 "propose no funding for Block 1B; "
                 "never flew.  Until v1.16.0 this row was marked OPERATIONAL "
                 "and priced at $4.1B, which is NASA OIG's per-Artemis-flight "
                 "figure including Orion and its service module, not a launch "
                 "price.  Now carries the same launch-only band as Block 1, a "
                 "floor for a vehicle that would have cost more.  Its 41 t GTO "
                 "figure had been scaled from TLI, not published, and is gone.  The shared band keeps Block 1's boundary and dollar years (General_Research rc-619).",
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NON-ROCKET LAUNCH, concept.  Every one of these promises a $/kg an order
    # of magnitude below the chemical rockets above, and every one is gated out
    # of Module 4.  Two things to read here rather than the price column:
    #
    #   • max_accel_g.  The kinetic launchers do not have a cost problem, they
    #     have a payload problem.  10,000 g passes bulk propellant, water and
    #     steel billets.  It does not pass a mining rig, a solar array, an
    #     optic, a reaction wheel or a radio.  A launch system that can only
    #     lift consumables changes the economics of a mining programme without
    #     lifting any of its hardware, and this pipeline has no way to express
    #     a split manifest.
    #   • origin.  A lunar mass driver or elevator beats everything here on
    #     $/kg and cannot be used until something is already on the Moon.
    #     Module 4 departs from Earth, so those rows are unreachable by
    #     construction rather than merely immature.
    # ═════════════════════════════════════════════════════════════════════════
    {
        "name":                          "SpinLaunch Orbital",
        "operator":                      "SpinLaunch",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "kinetic",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           4,
        "max_accel_g":                   10_000.0,
        "payload_leo_kg":                   200,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":             1_250_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "A vacuum centrifuge throws the vehicle and a small "
                 "rocket stage does the rest.  SpinLaunch's FAQ gives the Orbital Accelerator's release speed as approximately 5,000 mph (~2.2 km/s), a first-generation design for satellites up to 200 kg, and 10,000 G as the launch load its components endure.  What has flown is the separate Suborbital Accelerator, whose tenth flight was Flight Test 10 (2022-10-03), after its payloads were qualified at 10,000 G in a 12 m lab accelerator; no orbital system has flown.  TRL 4 is this table's own estimate for the orbital system, with no published assessment behind it.  On 2026-09-29 Meridian Space said SpinLaunch is separating into an independent company with a renewed focus on kinetic launch (General_Research rc-795).  "
                 "The $1.25M is called a published target, but no publication or calculation is recorded, and nothing says whether it covers the kick stage, integration or a demonstrated cadence: a SCENARIO, $6,250/kg on the 200 kg design (General_Research rc-556).",
    },
    {
        "name":                          "Light-gas gun (orbital)",
        "operator":                      "Green Launch / HARP lineage",
        "country":                       "USA / Canada",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "gun",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           3,
        "max_accel_g":                   30_000.0,
        "payload_leo_kg":                    30,
        "payload_gto_kg":                     0,
        "payload_escape_kg":                  0,
        "list_price_usd":               300_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Gerald Bull's HARP 16-inch gun put a 185 lb (84 kg) "
                 "projectile to 111 miles (180 km) at Yuma on 18 November 1966 "
                 "(Murphy & Bull, BRL Report 1327, p. 12; NASA/TM-2004-211523, "
                 "p. 181), the artillery altitude record that still stands (US "
                 "Army Yuma Proving Ground, 23 Aug 2016); this note said 180 kg "
                 "until data contract 1.31.0.  Orbital insertion needs a kick "
                 "stage that survives the shot: BRL hardened its basic Langmuir "
                 "payload to 30,000 g for the 7- and 16-inch guns (p. 31), the "
                 "row's max_accel_g, and gives about 15,000 g for 16-inch light "
                 "shots and 5,000 g for large 16-inch rocket systems (p. 12), so "
                 "the load depends on the shot and a kick stage needs its own "
                 "qualification.  Hydrogen light-gas guns reach 2.5 to nearly 7 "
                 "km/s at laboratory scale, NASA Ames's .301-calibre (7.5 mm) "
                 "AVGR (Test Planning Guide Rev. J, p. 60) (General_Research "
                 "rc-793).  Payload-limited to consumables forever.  The 30 kg and $300,000 are SCENARIOS with no traced source.  Green Launch's roadmap says 1 lb to LEO scaling to 100-1,000 lb, and a 2026 blog targets ~$220/kg; neither is tied to this configuration (General_Research rc-409).",
    },
    {
        "name":                          "StarTram (maglev)",
        "operator":                      "concept — Powell & Maise",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "maglev",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           2,
        "max_accel_g":                     30.0,
        "payload_leo_kg":                40_000,
        "payload_gto_kg":                15_000,
        "payload_escape_kg":             10_000,
        "list_price_usd":             1_600_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Superconducting maglev accelerator in an evacuated tube, "
                 "exiting at altitude through a magnetically-levitated tether. "
                 "The Gen-1 cargo variant is quoted near $40/kg — two orders "
                 "below anything flying — on a claimed ~$20B of infrastructure "
                 "and 30 g, which is survivable by hardware unlike the two rows "
                 "above.  TRL 2: no element of the launch tube has been built. "
                 "The $/kg assumes the capital is already sunk and the traffic "
                 "exists to amortise it, which is the assumption doing all the "
                 "work in every entry in this section.  Closest study: Powell, Maise & Rather (SPESIF 2010, Table 5.4) project $43/kg for 35-ton payloads at 10 launches a day, $19.25B of construction amortised over 10 years, $0.52M of a $1.50M cost per launch.  This row's $40/kg, 40 t payload and 2026 dollars are not that study's: it is a proponent projection, not a price (General_Research rc-486).",
    },
    {
        "name":                          "Skylon / SABRE",
        "operator":                      "concept — Reaction Engines",
        "country":                       "UK",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "airbreathing",
        "reusability":                   "full",
        "core_propellant":               "hydrolox",
        "first_flight_year":             None,
        "trl":                           4,
        "max_accel_g":                     3.0,
        "payload_leo_kg":                15_000,
        "payload_gto_kg":                 4_000,
        "payload_escape_kg":              2_000,
        "list_price_usd":            15_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Air-breathing single-stage-to-orbit spaceplane.  Reaction "
                 "Engines claimed in 2015 that its heat exchangers cool air from "
                 "1,000 C to -150 C in 1/100 s, and gave SABRE breathing air to "
                 "Mach 5.5 before switching to pure rocket mode as a design "
                 "capability (release of 15 Jun 2015, Notes to Editors 2-3).  In "
                 "2019 a ground test of the precooler (HTX) at airflow conditions "
                 "representing Mach 5 quenched air above 1,000 C in under 1/20 s "
                 "(UK Space Agency, 22 Oct 2019).  The full DEMO-A engine test was "
                 "not achieved in the grant period, though other components and "
                 "subsystems were tested (Aerospace Corporation, ATR-2022-00387, "
                 "pp. 18-19, 23-24).  Reaction Engines Ltd is in administration, "
                 "administrators appointed 31 October 2024 (Companies House) "
                 "(General_Research rc-794); status 'concept' here is a statement about the "
                 "company as much as the technology.  The $15M is a target with no recorded source, currency conversion, dollar year or R&D boundary: a SCENARIO, $1,000/kg on 15 t (General_Research rc-557).",
    },
    {
        "name":                          "Sea Dragon",
        "operator":                      "concept — Truax / Aerojet 1962",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "chemical_rocket",
        "core_propellant":               "kerolox",
        "first_flight_year":             None,
        "trl":                           2,
        "max_accel_g":                     4.0,
        "payload_leo_kg":               508_477,    # 1,121,000 lb expendable
        "payload_gto_kg":               200_000,
        "payload_escape_kg":            150_000,
        "list_price_usd":           300_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Truax's 1962 sea-launched pressure-fed two-stage vehicle: "
                 "1,121,000 lb (508.5 t) to a 299.8 nmi injection altitude "
                 "expendable, 1,100,000 lb with the first stage recovered, "
                 "Configuration No. 135 (Aerojet-General, NASA-CR-52817, NTRS "
                 "19880069339, Table II-A-1, p. II-A-6; Sec. II-C, p. II-C-2).  "
                 "Until data contract 1.30.0 the row carried 550 t, a rounded "
                 "figure with no source.  The 200 t GTO and 150 t escape cells "
                 "have no source and are SCENARIOS (General_Research rc-789).  "
                 "23 m in diameter, built to shipyard tolerances "
                 "in 8 mm steel rather than to aerospace ones; TRW reviewed the "
                 "design and found it sound (neither checked against the "
                 "report).  It is here because it is the "
                 "canonical demonstration that launch cost is an engineering "
                 "CHOICE about tolerance and scale, not a physical constant — "
                 "the entire premise the $/kg column rests on.  Its $300M is a target with no named cost study, dollar year, flight rate or reuse case: a SCENARIO, about $590/kg on 508.5 t (General_Research rc-558).",
    },
    {
        "name":                          "Lunar mass driver",
        "operator":                      "concept — O'Neill 1974",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "kinetic",
        "origin":                        "lunar_surface",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           3,
        "max_accel_g":                    1_000.0,
        "payload_leo_kg":               100_000,     # per year, to lunar escape; see notes
        "payload_gto_kg":                     0,
        "payload_escape_kg":            100_000,
        "list_price_usd":             1_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "Electromagnetically launch lunar regolith to escape velocity "
                 "— 2.4 km/s, against Earth's 11.2 — with no atmosphere in the "
                 "way.  The concept is O'Neill's (The Colonization of Space, Physics Today 27(9), 32-40, 1974).  Its basic model was built at MIT and demonstrated at Princeton in May 1977 by authors of NASA SP-428's chapter, who include O'Neill and Snow (Mass Drivers III: Engineering, p. 149); the source does not say which of them built it (General_Research rc-790).  "
                 "The $/kg is meant as electricity and amortisation, but no calculation is recorded: $1M is a SCENARIO annual cost against the 100,000 kg/yr throughput below, so its $10/kg is per kilogram of annual throughput, not a launch price (General_Research rc-559).  It is roughly two hundred times below the cheapest rocket here.\n"
                 "⚠️  The payload columns are ANNUAL THROUGHPUT, not per-launch "
                 "mass, and the origin is the lunar surface.  Module 4 departs "
                 "from Earth and prices a discrete launch, so it cannot read "
                 "either column correctly — which is why origin is gated rather "
                 "than merely status.  This row is a marker for a delivery "
                 "architecture the pipeline does not model, not an input to it.",
    },
    {
        "name":                          "Lunar space elevator",
        "operator":                      "concept — Pearson 1979",
        "country":                       "USA",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "tether",
        "origin":                        "lunar_surface",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           2,
        "max_accel_g":                      0.2,
        "payload_leo_kg":                50_000,     # per year; see notes
        "payload_gto_kg":                     0,
        "payload_escape_kg":             50_000,
        "list_price_usd":               500_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "A tether from the lunar surface through Earth-Moon L1. "
                 "Unlike an Earth elevator this needs NO new material: the "
                 "Moon's shallow well and the L1 balance point put the required "
                 "material strengths within those of available composites (Pearson 1979, J. Astronautical Sci. 27(1), abstract, p. 39); Eubanks & Radley (Space Policy 37, 2016, p. 98 and Table 1, p. 100) name Zylon (PBO) and Dyneema as available in quantity.  Neither names M5, so it is not claimed (General_Research rc-792).  $500,000 is a SCENARIO annual cost with no calculation, against 50,000 kg/yr, so its $10/kg is per kilogram of annual throughput (General_Research rc-560).  "
                 "It is a manufacturing "
                 "and capital problem, not a materials-science one — the single "
                 "most under-appreciated entry in this table.\n"
                 "⚠️  Same caveats as the lunar mass driver: annual throughput, "
                 "lunar origin, gated.",
    },
    {
        "name":                          "Earth space elevator",
        "operator":                      "concept — Artsutanov 1960",
        "country":                       "USSR",
        "status":                        "concept",
        "availability":                  "unavailable",
        "launch_type":                   "tether",
        "reusability":                   "not_applicable",
        "core_propellant":               "not_applicable",
        "first_flight_year":             None,
        "trl":                           1,
        "max_accel_g":                      0.1,
        "payload_leo_kg":                20_000,     # per year; see notes
        "payload_gto_kg":                20_000,
        "payload_escape_kg":             20_000,
        "list_price_usd":             2_000_000,
        "price_basis":                   "target",
        "reference_year":          _REF_YEAR_LAUNCH,
        "notes": "The one that needs a material nobody has.  The concept is Artsutanov's ('V kosmos na elektrovoze', Komsomolskaya Pravda, 31 Jul 1960, as Raitt 2015, New Space 3(4), 231-238, ref. 2, cites it; the original is unread).  A geostationary "
                 "tether wants ~50-100 GPa·cm³/g of specific strength; carbon "
                 "nanotube achieves it in single tubes millimetres long and "
                 "nothing has been spun into a macroscopic fibre within an "
                 "order of magnitude of it.  Those figures and the TRL are this table's own statements with no source pinned: NASA's NTRS 20040161582 abstract (Smitherman 2004) names CNT composites as a critical technology and gives none of them (General_Research rc-791).  $2M is a SCENARIO annual cost with no source or calculation, against 20,000 kg/yr of throughput, so its $100/kg is per kilogram of annual throughput (General_Research rc-561).  TRL 1, and unlike every other row "
                 "here the gap is physics of materials rather than money.  "
                 "Listed so that its absence is not read as an oversight, and "
                 "so the LUNAR elevator two rows up is not tarred with it.",
    },
]

_LAUNCH_STATUS_VALUES = {"operational", "development", "concept", "retired"}

# Closed vocabularies for the v1.16.0 columns.  Filter columns, so a typo
# silently empties a filtered search; checked at import like `status`.
_LAUNCH_VOCAB = {
    "availability":    {"open", "restricted", "government_only", "sold_out",
                        "unavailable"},
    "reusability":     {"expendable", "first_stage", "side_boosters",
                        "partial", "full", "not_applicable"},
    "core_propellant": {"kerolox", "methalox", "hydrolox", "hypergolic",
                        "solid", "propalox", "not_applicable"},
    "price_basis":     {"published", "contract", "reported", "estimate",
                        "target"},
}

# Stated on every row; no default, because a wrong default here is silent.
_LAUNCH_REQUIRED = ("country", "availability", "core_propellant",
                    "first_flight_year", "price_basis")

_DESTINATIONS = ("leo", "gto", "escape")

# Output column order.  The pre-1.16.0 columns keep their positions so a
# consumer that reads the CSV by position does not move; everything new is
# appended after them.
_LAUNCH_COLUMNS = (
    "name", "operator", "status",
    "payload_leo_kg", "payload_gto_kg", "payload_escape_kg",
    "fairing_volume_m3", "list_price_usd",
    "usd_per_kg_to_leo", "usd_per_kg_to_gto", "usd_per_kg_to_escape",
    "reference_year", "notes",
    "launch_type", "origin", "trl", "max_accel_g",
    "tanker_flights_for_escape",
    # v1.16.0
    "country", "availability", "reusability", "core_propellant",
    "first_flight_year", "price_basis",
    "list_price_usd_low", "list_price_usd_high",
    "payload_leo_kg_low", "payload_leo_kg_high",
    "payload_gto_kg_low", "payload_gto_kg_high",
    "payload_escape_kg_low", "payload_escape_kg_high",
    "usd_per_kg_to_leo_low", "usd_per_kg_to_leo_high",
    "usd_per_kg_to_gto_low", "usd_per_kg_to_gto_high",
    "usd_per_kg_to_escape_low", "usd_per_kg_to_escape_high",
    # v1.17.0
    "fairing_basis",
)


def _usd_per_kg(price, payload):
    """Whole dollars per kilogram, or NaN where the vehicle does not go."""
    if payload is None or not math.isfinite(payload) or payload <= 0:
        return np.nan
    return round(price / payload)


def band_centre(low, high):
    """The headline of a band: its geometric mean, to 3 significant figures.

    Geometric rather than arithmetic because launch prices and payloads are
    uncertain by FACTORS, not by fixed amounts: $450M-$2.1B is "within ~2x
    either way of ~$1B", and the arithmetic midpoint ($1.28B) sits closer to
    the top than that.  It also makes the derived $/kg behave: when price and
    payload are both geometric means, their ratio is exactly the geometric
    mean of the $/kg band's own ends, before rounding.

    3 significant figures because the band is the claim and the centre is a
    summary of it; a nine-digit centre would be false precision.  Clamped back
    inside the band, which rounding can otherwise step out of on a narrow one
    (18,814-18,850 kg centres at 18,832, which rounds to 18,800).

    Uses only sqrt and decimal formatting, both correctly rounded, so the
    committed CSV stays byte-identical on every platform.
    """
    if not (math.isfinite(low) and math.isfinite(high)):
        return np.nan
    if low == high:
        return low
    if low <= 0:
        raise ValueError("a band with a zero or negative end has no "
                         "geometric centre: [%s, %s]" % (low, high))
    centre = float("%.3g" % math.sqrt(low * high))
    return int(min(max(centre, low), high))


def _check_band(row: dict, low_key: str, mid_key: str, high_key: str) -> None:
    """A headline outside its own band is a typo or a stale edit, not a range."""
    lo, mid, hi = row[low_key], row[mid_key], row[high_key]
    if all(math.isfinite(x) for x in (lo, mid, hi)) and not lo <= mid <= hi:
        raise ValueError(
            f"launch vehicle {row['name']!r}: {mid_key} {mid} is outside its "
            f"own band [{lo}, {hi}]")
    if math.isfinite(mid) != math.isfinite(lo) or math.isfinite(mid) != math.isfinite(hi):
        raise ValueError(
            f"launch vehicle {row['name']!r}: {mid_key} and its band disagree "
            f"about whether a figure is published")


def _apply_launch_defaults(rows: List[dict], fairings: dict = None) -> None:
    """Fill the defaulted fields, derive the $/kg columns, and check the row.

    Keeps a conventional expendable rocket's entry to the fields that make it
    that particular rocket, rather than restating `launch_type =
    "chemical_rocket"` seventy times.  Mutates in place, once, at import, and
    leaves each row's keys in `_LAUNCH_COLUMNS` order.
    """
    for row in rows:
        for key, default in _LAUNCH_DEFAULTS.items():
            row.setdefault(key, default)
        if row["status"] not in _LAUNCH_STATUS_VALUES:
            raise ValueError(
                f"launch vehicle {row['name']!r} has status {row['status']!r}; "
                f"Module 4 gates on this field, so it must be one of "
                f"{sorted(_LAUNCH_STATUS_VALUES)}"
            )
        for key in _LAUNCH_REQUIRED:
            if key not in row:
                raise ValueError(
                    f"launch vehicle {row['name']!r} does not state {key!r}; "
                    f"it has no default, on purpose")
        for key, allowed in _LAUNCH_VOCAB.items():
            if row[key] not in allowed:
                raise ValueError(
                    f"launch vehicle {row['name']!r} has {key} {row[key]!r}; "
                    f"must be one of {sorted(allowed)}")

        # A row states EITHER one figure OR a low and a high.  One figure is a
        # band of zero width; a band's headline is its geometric centre and is
        # derived, never typed, so the two can not drift apart.
        for mid in ("list_price_usd",) + tuple(
                "payload_%s_kg" % d for d in _DESTINATIONS):
            lo_k, hi_k = mid + "_low", mid + "_high"
            if mid in row:
                if lo_k in row or hi_k in row:
                    raise ValueError(
                        f"launch vehicle {row['name']!r} states {mid} AND a "
                        f"band; with a band, {mid} is derived as its centre, "
                        f"so state only {lo_k} and {hi_k}")
                row[lo_k] = row[hi_k] = row[mid]
            else:
                if lo_k not in row or hi_k not in row:
                    raise ValueError(
                        f"launch vehicle {row['name']!r} states neither {mid} "
                        f"nor both of {lo_k} and {hi_k}")
                if not row[lo_k] <= row[hi_k]:
                    raise ValueError(
                        f"launch vehicle {row['name']!r}: {lo_k} "
                        f"{row[lo_k]} is above {hi_k} {row[hi_k]}")
                row[mid] = band_centre(row[lo_k], row[hi_k])
            _check_band(row, lo_k, mid, hi_k)

        # Derived, never typed.
        for dest in _DESTINATIONS:
            col = "usd_per_kg_to_%s" % dest
            pay = "payload_%s_kg" % dest
            for suffix in ("", "_low", "_high"):
                if col + suffix in row:
                    raise ValueError(
                        f"launch vehicle {row['name']!r} types {col + suffix}; "
                        f"it is derived from price and payload, so delete it")
            row[col] = _usd_per_kg(row["list_price_usd"], row[pay])
            row[col + "_low"] = _usd_per_kg(row["list_price_usd_low"],
                                            row[pay + "_high"])
            row[col + "_high"] = _usd_per_kg(row["list_price_usd_high"],
                                             row[pay + "_low"])

        # Derived, never typed: the fairing volume and how it was obtained.
        for col in ("fairing_volume_m3", "fairing_basis"):
            if col in row:
                raise ValueError(
                    f"launch vehicle {row['name']!r} types {col}; it is derived "
                    f"in fairings.py from a cited source, so delete it")
        fairing = (FAIRINGS if fairings is None else fairings).get(row["name"])
        if fairing is None:
            raise ValueError(
                f"launch vehicle {row['name']!r} has no entry in fairings.py; "
                f"every row states where its fairing volume comes from, or "
                f"why there is none")
        row["fairing_volume_m3"] = fairing["volume"]
        row["fairing_basis"] = fairing["basis"]
        row["notes"] = (row["notes"].rstrip()
                        + "  Fairing volume: " + fairing["source"] + ".")

        unknown = set(row) - set(_LAUNCH_COLUMNS)
        if unknown:
            raise ValueError(
                f"launch vehicle {row['name']!r} carries unknown keys "
                f"{sorted(unknown)}")
        ordered = {k: row[k] for k in _LAUNCH_COLUMNS}
        row.clear()
        row.update(ordered)


_apply_launch_defaults(LAUNCH_VEHICLES_REFERENCE)

# The other half of the register: a fairing entry with no row behind it is a
# source still being cited for a vehicle that has gone.
_orphans = set(FAIRINGS) - {v["name"] for v in LAUNCH_VEHICLES_REFERENCE}
if _orphans:
    raise ValueError(f"fairings.py cites vehicles with no launch row: "
                     f"{sorted(_orphans)}")

say(f"OK  Launch vehicles reference loaded - {len(LAUNCH_VEHICLES_REFERENCE)} vehicles "
      f"({sum(1 for v in LAUNCH_VEHICLES_REFERENCE if v['status'] == 'operational')} operational, "
      f"{sum(1 for v in LAUNCH_VEHICLES_REFERENCE if v['status'] == 'development')} development, "
      f"{sum(1 for v in LAUNCH_VEHICLES_REFERENCE if v['status'] == 'concept')} concept, "
      f"{sum(1 for v in LAUNCH_VEHICLES_REFERENCE if v['status'] == 'retired')} retired)")
