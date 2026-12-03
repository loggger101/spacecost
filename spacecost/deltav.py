# -*- coding: utf-8 -*-
"""Mission delta-v reference table: trajectory segments in m/s, with durations.

Extracted verbatim from economicspace modules/transportation.py, pipeline_version 1.14.0,
commit b0b18b2de301653ee23de1bd3779867ae5b617a1 (2026-09-04).
"""

from typing import List

from ._log import say

# ─────────────────────────────────────────────────────────────────────────────
# MISSION Δv REFERENCE TABLE
# ─────────────────────────────────────────────────────────────────────────────
# Typical Δv (m/s) and trip duration (yr) for each segment of a round-trip
# asteroid mining mission.  Sources: NASA NTRS, JPL design handbooks,
# Asterank's mission-design statistics.  Δv values are representative
# means; Module 4 should override per-asteroid using the orbital elements
# from Module 1 (semi_major_axis_au, eccentricity, inclination) where
# tighter accuracy is needed.

DELTA_V_REFERENCE: List[dict] = [
    {"segment": "surface  →  LEO ascent",         "dv_m_per_s":  9_400, "duration_yr": 0.001,
     "notes": "Textbook value including gravity + drag losses (Curtis "
              "'Orbital Mechanics for Engineering Students').  "
              "Already priced into LAUNCH_VEHICLES.  No Curtis edition, page or target orbit is recorded for the 9,400 m/s, so it is a SCENARIO round figure; NASA NTRS 20030066115 (Beaurain et al. 2003) supports only the ~9 km/s scale with gravity and drag, 4.4% below (General_Research rc-766)."},
    {"segment": "LEO  →  GTO",                    "dv_m_per_s":  2_440, "duration_yr": 0.001,
     "notes": "Two-body perigee burn from a ~250-km parking orbit (mu "
              "398,600.4418 km^3/s^2, R_E 6,378 km).  The other Earth-orbit "
              "rows use 200 km, which gives the 2,455 of the perigee-burn row."},
    {"segment": "LEO  →  Earth escape (C3=0)",    "dv_m_per_s":  3_200, "duration_yr": 0.003,
     "notes": "C3=0 escape from 200-km LEO; same magnitude as TLI."},
    {"segment": "LEO  →  easy NEA (low-Δv class)","dv_m_per_s":  4_500, "duration_yr": 1.0,
     "notes": "Per Elvis et al. 2011 (arXiv:1105.4152): ultra-low Δv NEAs are "
              "~65 of 6699 known NEOs as of 2010 — bottom decile of accessibility."},
    {"segment": "LEO  →  average NEA",            "dv_m_per_s":  6_500, "duration_yr": 1.5,
     "notes": "Near the peak of the NEA Δv distribution, 6.65 km/s in the "
              "Benner compilation per Elvis et al. 2011 (arXiv:1105.4152); a "
              "peak, not a median (SsODNet's ssoBFT puts the NEA median at "
              "8.88 km/s).  Matches OSIRIS-REx Bennu mission profile."},
    {"segment": "LEO  →  hard NEA",               "dv_m_per_s":  8_500, "duration_yr": 2.0,
     "notes": "The boundary of main-belt access: the 5th percentile of "
              "SsODNet's main-belt Δv (ssoBFT, 8.49 km/s), and below its NEA "
              "median of 8.88 km/s, so not an upper-decile NEA."},
    {"segment": "LEO  →  main-belt asteroid",     "dv_m_per_s": 10_500, "duration_yr": 3.5,
     "notes": "Per Taylor et al. 2018 'Δv map of Main Belt Asteroids' "
              "(Acta Astronautica 146:73) — Hohmann transfer to ~2.7 AU."},
    {"segment": "Asteroid station-keeping",       "dv_m_per_s":    200, "duration_yr": 0.5,
     "notes": "ENGINEERING ESTIMATE: proximity ops and sample retrieval.  No "
              "document gives this 200 m/s; OSIRIS-REx's navigation record "
              "(Antreasian et al. 2021) shows maintenance burns far below it "
              "and publishes no budget.  The 200 m/s and 0.5 yr are SCENARIOS "
              "for a mining stay: at Bennu OSIRIS-REx flew 114 maneuvers in "
              "2.5 years of close proximity, the smallest 0.09 mm/s, with "
              "desaturations of 0.21 ± 0.20 mm/s (NTRS 20210025471, pp. "
              "29-30), event statistics and not a budget, and no source gives "
              "the stay (General_Research rc-539)."},
    {"segment": "NEA  →  Earth return (propulsive)","dv_m_per_s":  5_500, "duration_yr": 1.5,
     "notes": "SCENARIO: called symmetric to the outbound leg, powered with no "
              "aerobraking, but no trajectory gives 5,500 m/s or 1.5 years and "
              "the endpoint orbit is not defined.  Comparator: Cohen et al.'s "
              "NIAC asteroid prospector (2013, Sec. 4.2.2) budgets 6.0 km/s for "
              "every post-departure burn including propulsive capture to LEO; its "
              "Table 4.1 legs for asteroid arrival and departure and Earth arrival "
              "sum to 5.10 km/s (General_Research rc-514)."},
    {"segment": "NEA  →  Earth return (aerocap)", "dv_m_per_s":  1_500, "duration_yr": 1.5,
     "notes": "Aerocapture replaces most of the propulsive capture (heat-shield "
              "mass penalty captured separately under operational_costs TPS "
              "row).  The size of the saving is not sourced: NASA puts an "
              "all-propulsive circular insertion for NEO return at ~4-5 km/s "
              "(ISPT, Aerocapture for Discovery Missions, 2010, p. 12) and "
              "gives no aerocapture residual, and this row's endpoint orbit is "
              "not defined, so 1,500 m/s is a placeholder (General_Research "
              "rc-293).  So the 1,500 m/s is a SCENARIO placeholder with no inbound v-infinity, interface or target orbit: Dutta et al.'s 1-2 km/s is a fully propulsive insertion comparator, and ISPT's 4-5 km/s an all-propulsive class marker (General_Research rc-694)."},
    {"segment": "Main belt  →  Earth return",     "dv_m_per_s":  7_500, "duration_yr": 4.0,
     "notes": "SCENARIO: long cruise; favours electric propulsion.  Taylor et "
              "al. 2018 compute LEO-to-main-belt rendezvous only (outbound "
              "transfers of 282-535 days, 96 targets under 7.5 km/s), so they "
              "give neither this return delta-v nor the 4 years "
              "(General_Research rc-515)."},
    {"segment": "Lunar surface  →  LEO",          "dv_m_per_s":  5_900, "duration_yr": 0.01,
     "notes": "Reference for lunar-relay arch, built from flown parts but never "
              "flown as one: LM ascent to lunar orbit (Apollo 14, 15 and 17: "
              "1,847-1,852 m/s, the Lunar surface → LLO row), then trans-earth "
              "injection (the SPS burns of Apollo 8, 10-12 and 14-17: 3,042-"
              "3,680 ft/s, i.e. 927-1,122 m/s; NASA SP-4029; Apollo 13's "
              "free-return abort burn left out), then a propulsive capture "
              "into LEO, which Apollo never flew (it entered directly), taken "
              "as about the TLI magnitude (3,150 m/s, the LEO → TLI row).  "
              "Those sum to ~5,930-6,120 m/s; 5,900 sits just below.  Until "
              "0.12.6 this note called the row 'Apollo Lunar Module ascent + "
              "plane change'; the LM ascent made no plane change toward LEO."},

    # ── Delivery ladder above LEO  (v1.4.0) ──────────────────────────────────
    # These price the "launch cost avoided" for material sold in space, and
    # give Module 4 the return-leg budget for a non-Earth-surface delivery.
    {"segment": "LEO  →  TLI (trans-lunar injection)", "dv_m_per_s": 3_150, "duration_yr": 0.01,
     "notes": "Apollo TLI 3.05-3.20 km/s (NASA SP-4029 / Apollo-by-the-Numbers). "
              "Effectively the same burn as LEO→Earth-escape, 50 m/s cheaper "
              "because the Moon is bound rather than at C3=0."},
    {"segment": "TLI  →  NRHO insertion",         "dv_m_per_s":    450, "duration_yr": 0.01,
     "notes": "Near-rectilinear halo orbit insertion for Gateway / Orion, "
              "400-450 m/s from TLI to NRHO for fast Gateway access (Benson, "
              "Asher & Reese 2025, NTRS 20250000718, slide 5); 450 is the "
              "upper end of that range.  Whitley & Martinez 2015, 'Options "
              "for Staging Orbits in Cis-Lunar Space' (NTRS 20150019648), "
              "gives NRO-to-LLO access, 730 m/s (Table 3), and no TLI-to-NRHO "
              "figure, so it is context, not the number's source "
              "(General_Research rc-683).  "
              "That NRHO is the cheapest usefully-stable depot orbit is a "
              "model judgement: Whitley et al. 2017 (GLEX-2017-3.2A.1, NTRS "
              "20170004964, p. 2) compare staging orbits for a crewed "
              "lunar-landing architecture, NRHO 1,500 m/s in total against "
              "1,600 for an L2 halo and 1,800 for a DRO, with LLO's 1,000 "
              "excluded on Orion's propellant capability.  A scoped "
              "staging-orbit trade, not a depot cost ranking "
              "(General_Research rc-810)."},
    {"segment": "LEO  →  cislunar NRHO depot",    "dv_m_per_s":  3_600, "duration_yr": 0.02,
     "notes": "TLI + NRHO insertion, an approximate cross-study benchmark: "
              "3,140 m/s TLI from a 185 km parking orbit (NASA-CR-195527, "
              "Table 2.1) plus 400-450 m/s TLI to NRHO (Benson, Asher & Reese "
              "2025) sum to 3,540-3,590, from different missions, so the +/-2% "
              "band is not verified (General_Research rc-357).  This is the "
              "Δv that a kilogram of "
              "asteroid material delivered to NRHO AVOIDS having to be lifted "
              "through — it sets the cislunar sale price in Module 2."},

    # ── Geostationary orbit  (v1.14.0) ────────────────────────────────
    # The one destination in this table with a paying customer today: ~550
    # active satellites, and MEV-1 and MEV-2 have already docked with and
    # station-kept commercial GEO spacecraft.
    #
    # ⚠️  The plane change is the term intuition drops.  A launch from
    # Canaveral parks at 28.5 deg and GEO is equatorial, so the apogee burn
    # buys the inclination as well as the circularisation, and it is 1,836 m/s
    # rather than the 1,477 a coplanar circularisation would cost.
    {"segment": "LEO  →  GTO (perigee burn)",     "dv_m_per_s":  2_455, "duration_yr": 0.001,
     "notes": "Perigee burn from a 200-km parking orbit onto a transfer "
              "ellipse with apogee at 42,164 km: v_p(GTO) 10.239 - v_LEO "
              "7.784 km/s.  Matches the ~2.44-2.46 km/s every GTO launch "
              "quotes."},
    {"segment": "GTO  →  GEO (circularise + plane change)", "dv_m_per_s": 1_836, "duration_yr": 0.01,
     "notes": "One apogee burn doing two jobs: raise 1.597 km/s to the 3.075 "
              "km/s circular speed AND remove 28.5 deg of inclination, "
              "combined by the law of cosines rather than added.  Coplanar it "
              "would be 1,477; the 359 m/s difference is what an equatorial "
              "launch site is worth.  The 28.5 deg is a named reference scenario, a launch from Cape Canaveral's latitude into a 28.5 deg LEO (the SLS tables' typical LEO), not a trajectory-specific transfer plane; the Cape latitude and that LEO are comparators for it (General_Research rc-604)."},
    {"segment": "LEO  →  GEO depot",              "dv_m_per_s":  4_291, "duration_yr": 0.01,
     "notes": "GTO (2,455) + apogee (1,836).  This is the Δv a kilogram "
              "delivered to a GEO servicing depot AVOIDS being lifted "
              "through, and it sets the geo sale price in Module 2.  Flown as "
              "TWO stages there, and staging is worth 5.3%: 2.945 kg in LEO "
              "per kg at GEO against 3.101 single-stage."},
    {"segment": "GEO  →  Earth (deorbit to entry)", "dv_m_per_s": 1_488, "duration_yr": 0.01,
     "notes": "Lowering perigee from GEO into the atmosphere: 3.075 circular "
              "down to the 1.587 km/s apogee speed of an entry ellipse.  "
              "Twelve times the LEO deorbit burn, because the whole point of "
              "GEO is that it is a long way up."},

    # ── Lunar surface  (v1.5.0) ──────────────────────────────────────────────
    {"segment": "TLI  →  low lunar orbit (LOI)", "dv_m_per_s":    900, "duration_yr": 0.01,
     "notes": "Apollo lunar-orbit insertion, 0.9 km/s (NASA SP-4029).  Larger "
              "than NRHO insertion because LLO is a much more tightly bound "
              "orbit, which is why NRHO's insertion is the cheaper one; that "
              "it is the cheaper depot is the model judgement the NRHO row "
              "states (General_Research rc-810)."},
    {"segment": "NRHO  →  low lunar orbit",      "dv_m_per_s":    730, "duration_yr": 0.00137,
     "notes": "Gateway-to-LLO transfer, ~0.73 km/s (Whitley & Martinez 2016). "
              "The price a cislunar depot pays to service the surface.  "
              "Duration 0.5 day (0.00137 yr), the transfer time Whitley & "
              "Martinez give with the 730 m/s for NRO to polar LLO (Table 3, "
              "p. 4; Table 6, p. 8); 0.01 yr until data contract 1.30.0 "
              "(General_Research rc-691)."},
    {"segment": "LLO  →  lunar surface (descent)", "dv_m_per_s": 2_050, "duration_yr": 0.001,
     "notes": "Apollo LM powered descent as flown: the descent engine's "
              "velocity change on Apollo 15, 16 and 17 was 6,813, 6,703 and "
              "6,698 ft/s, i.e. 2,077, 2,043 and 2,042 m/s (NASA SP-4029, "
              "lunar-orbit phase tables), mean 2,054, rounded to 2,050.  That "
              "includes the hover and terminal-guidance reserve the J-missions "
              "actually burned.  Until 0.9.0 this row carried 1,870 m/s, "
              "attributed to the same source, which holds no such figure.  No "
              "atmosphere means no aerobraking is available — every metre per "
              "second is paid for propulsively, which is why the Moon is "
              "expensive to reach despite being close."},
    {"segment": "Lunar surface  →  LLO (ascent)", "dv_m_per_s": 1_850, "duration_yr": 0.001,
     "notes": "Apollo LM ascent to lunar orbit as flown: the ascent engine's "
              "velocity change on Apollo 14, 15 and 17 was 6,066, 6,059 and "
              "6,076 ft/s, i.e. 1,849, 1,847 and 1,852 m/s (NASA SP-4029), "
              "mean 1,849, rounded to 1,850.  Smaller than the descent, which "
              "carries the hover and landing reserve an ascent does not.  New "
              "in 0.9.0; until then the downleg took the descent row as a "
              "symmetric ascent."},
    {"segment": "LEO  →  lunar surface",         "dv_m_per_s":  6_100, "duration_yr": 0.02,
     "notes": "TLI (3,150) + LOI (900) + descent (2,050); 5,920 until 0.9.0, "
              "when the descent row was re-pinned to what Apollo flew.  The "
              "single-stage composite: the delivery chain flies TLI + LOI and "
              "the descent as two stages instead."},

    # ── Mars  (v1.5.0) ───────────────────────────────────────────────────────
    {"segment": "LEO  →  trans-Mars injection",  "dv_m_per_s":  3_600, "duration_yr": 0.7,
     "notes": "Minimum-energy Hohmann TMI at a favourable opportunity; the "
              "real figure swings ~3.5-4.1 km/s across the 26-month synodic "
              "cycle (NASA DRA 5.0 Fig 4-2: 3.545-4.103 km/s over 2028-2046, "
              "departing a 407-km orbit).  The low end is used, so the delivered "
              "cost is a LOWER bound."},
    {"segment": "Mars entry  →  surface (retroprop)", "dv_m_per_s": 800, "duration_yr": 0.001,
     "notes": "Terminal propulsive descent after aeroentry and parachutes. "
              "MSL's sky-crane phase used ~0.4 km/s; Starship-class EDL "
              "estimates run 0.5-1.0 km/s for supersonic retropropulsion of a "
              "heavy lander.  800, near the middle of that band, is taken.  "
              "NASA DRA 5.0 Table 4-3 sizes its 110-t lander's descent at 595 "
              "m/s plus 15 m/s of deorbit, inside the band, so 800 is the "
              "conservative side of the one institutional figure.  No "
              "delivery chain flies this row since data contract 1.31.1: "
              "spacecost.delivery's 0.30 Mars entry-to-rover fraction "
              "already discards the descent stage, so a burn after it "
              "counted the powered descent twice (General_Research "
              "rc-981)."},
    {"segment": "Mars surface  →  low Mars orbit", "dv_m_per_s": 4_100, "duration_yr": 0.001,
     "notes": "Mars ascent including gravity and drag losses, a scenario "
              "value carrying margin: NASA Langley's two-stage ascent to a 100 "
              "x 100 km, 30 deg LMO is 3,950 m/s with main burns only and no "
              "reserves or residuals (Lewis et al. 2020, Table 2), and a 100 km "
              "circular LMO with a 20% gravity-loss allowance is 4,200 m/s "
              "(Palaszewski, NTRS 20210026187, Table 3); 4,100 sits between "
              "them (General_Research rc-377).  NASA DRA 5.0 sizes its MAV by "
              "mass and engines and states no ascent Δv.  Relevant only to the downleg — shipping material "
              "OFF Mars — and it is brutal enough that nothing mined for a "
              "Mars base is worth flying home."},
    {"segment": "Low Mars orbit  →  Earth (TEI)", "dv_m_per_s": 2_100, "duration_yr": 0.7,
     "notes": "Trans-Earth injection from LMO, two-body derivation: the "
              "circularise-from-hyperbola burn at v_inf 2.65 km/s (see the MOI "
              "row) run in reverse.  Not a DRA 5.0 figure; DRA's only TEI is "
              "1.563 km/s from the 1-sol orbit."},

    # ── Mars orbit depot  (v1.13.0) ─────────────────────────────────────
    # The 1-sol elliptical staging orbit, 250 x 33,793 km altitude, is where
    # NASA DRA 5.0 parks a Mars vehicle.  Its period matches a sol (24.60 h
    # against 24.62), and capture only has to BIND the orbit rather than
    # circularise it.  That is the same argument NRHO wins on in cislunar
    # space, and here it is worth 1.2 km/s against low Mars orbit.
    #
    # ⚠️  These three rows are the citation home for Module 2's
    # _DELIVERY_LEGS["mars_orbit"] and Module 4's _MARS_1SOL constants.  The
    # rule stated above _DELIVERY_LEGS is that every Δv it charges appears
    # here; if you retune the depot orbit, retune it in this table first.
    {"segment": "Mars arrival  →  1-sol orbit (MOI)", "dv_m_per_s": 900, "duration_yr": 0.01,
     "notes": "Propulsive capture into the 250 x 33,793 km 1-sol orbit at a "
              "Hohmann arrival v_infinity of 2.65 km/s (two-body Hohmann "
              "derivation, 2.649 km/s; DRA 5.0 parks in this orbit but states "
              "no arrival v_infinity).  The "
              "periapsis burn sqrt(v_esc^2 + v_inf^2) - v_ellipse at a radius "
              "of 3,646 km is 0.90 km/s, against 2.10 km/s to circularise "
              "into a 200-km orbit at the same arrival energy.  The saving is "
              "the apoapsis that is never brought down."},
    {"segment": "LEO  →  Mars 1-sol orbit depot", "dv_m_per_s": 4_500, "duration_yr": 0.7,
     "notes": "TMI (3,600) + MOI (900).  This is the Δv a kilogram of asteroid "
              "material delivered to a Mars-orbit depot AVOIDS being lifted "
              "through, and it sets the mars_orbit sale price in Module 2.  "
              "Nothing enters the atmosphere and nothing lands, so unlike "
              "mars_surface there is no 30% entry-survival fraction stacked "
              "on top of it."},
    {"segment": "1-sol Mars orbit  →  Earth (TEI)", "dv_m_per_s": 900, "duration_yr": 0.7,
     "notes": "Trans-Earth injection at periapsis, symmetric with MOI: the "
              "minimum-energy Hohmann floor, which no NASA DRA 5.0 opportunity "
              "reaches.  DRA's all-propulsive TEI from this orbit is 1.563 km/s "
              "in all eight 2031-2046 opportunities (Fig 4-2), because it flies "
              "a fast return.  The floor is used, so a return from this orbit "
              "is priced at its cheapest.  A seventh of the 6,200 m/s a "
              "kilogram on the SURFACE has to pay (a quarter at DRA's figure; "
              "4,100 ascent + 2,100 TEI from LMO), which is why material "
              "mined for a Mars-orbit depot can still route home when "
              "material landed on Mars cannot."},

    # ── Asteroid return legs by delivery destination  (v1.4.0) ───────────────
    # Reference magnitudes only; Module 4 computes these per-asteroid from the
    # actual arrival v_infinity.  Quoted here at v_inf = 3 km/s, a typical NEA
    # return, so the three architectures can be compared at a glance.
    {"segment": "NEA  →  LEO delivery (propulsive)", "dv_m_per_s": 3_626, "duration_yr": 1.5,
     "notes": "Circularising into LEO from a v_inf=3 km/s arrival hyperbola: "
              "sqrt(v_esc^2 + v_inf^2) - v_circ at 200 km.  The most expensive "
              "destination to reach propulsively — LEO sits deepest in the well "
              "of the three, which is exactly why material there is worth most "
              "per kg and costs most to deliver.  Computed by Module 4's "
              "_leo_departure_dv_km_s; excludes the asteroid-departure burn."},
    {"segment": "NEA  →  cislunar NRHO (Oberth capture)", "dv_m_per_s": 944, "duration_yr": 1.6,
     "notes": "Capture at a low perigee into an ellipse reaching lunar distance "
              "(494 m/s at v_inf=3 km/s, taking the Oberth benefit of burning "
              "deep in the well), then NRHO insertion at apogee (450 m/s). "
              "3.8x cheaper than propulsive LEO capture, and the destination "
              "is worth MORE per kg — the two effects compound.  Computed by "
              "Module 4's _cislunar_capture_dv_km_s; excludes the "
              "asteroid-departure burn.  The advantage widens as arrival "
              "energy falls: 5.6x at v_inf=1 km/s, 2.7x at 5 km/s.  The 1.6-year duration is a SCENARIO with no trajectory, start or end event recorded.  The KISS Asteroid Retrieval Feasibility Study (2012, p. 27 and Table 4, p. 28) gives its 40 kW SEP retrieval of 2008 HU4 a 6.0-year transfer to the Earth-Moon system and 10.2 years in all, a low-thrust vehicle towing a 250-1,300 t asteroid, so a scope comparator only (General_Research rc-544)."},
    {"segment": "NEA  →  LEO delivery (aerobraked)", "dv_m_per_s": 100, "duration_yr": 2.0,
     "notes": "Aerocapture into a high ellipse, then multi-pass aerobraking to "
              "circularise; drag does the work, so the propulsive cost is only "
              "the periapsis-raise burn out of the atmosphere.  Mars Global "
              "Surveyor (1997-99), Odyssey (2001-02) and MRO (2006) all flew "
              "this for real; drag removed ~1.2 km/s from Magellan's and MGS's "
              "orbits, and campaigns ran ~2.5-10 months of passes (Lyons, JPL; "
              "Long et al. 2007).  Buys Δv with TPS mass and MONTHS of time — the "
              "duration figure carries that."},
]

say(f"OK  Mission dv reference loaded - {len(DELTA_V_REFERENCE)} trajectory segments")
