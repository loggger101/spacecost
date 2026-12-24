# Changelog

Two version numbers live in this project and they mean different things. Read
[the README](README.md#two-numbers-and-they-are-not-the-same-number) before
assuming a bump here moved a value.

    pipeline_version        the DATA contract, stamped into every output CSV
    spacecost.__version__   the PACKAGE release

**The rule is one-directional: changing any row means bumping
`pipeline_version`, and bumping it is NOT evidence that a row changed.** Nothing
may read a version as proof that a number moved.

## Package releases

### 0.24.0 - 2026-12-21

**Xenon's tank is the one Dawn flew. Data contract 1.31.1 → 1.32.0:
`tank_kg_per_L` moves on the two xenon rows, "Xenon  (Hall / ion)" and
"Nuclear electric  (NEP, xenon)", and no other value moves.**

- **0.051 kg of tank per kg of xenon, was 0.0205.** Dawn carried 425 kg in a
  21.6 kg tank (Valentian, US 8,893,514 B2, column 1, which gives
  communications satellites 10 to 13%). The old figure was the COPV burst
  relation at 10 MPa, 0.0383 kg/L; the rows now carry 0.0953 kg/L.
- **Argon, krypton and nitrogen keep the relation.** No flown tank mass was
  found for them, so xenon and the other bottled gases are no longer on one
  basis: the comparison now favours the others, and the notes say so.
- **No price moves.** No delivery chain or downleg flies on xenon, and nothing
  in the summary table reads a tank mass.
- **Notes.** The COPV row in `storage_systems` still quoted the tank fractions
  of contract 1.27; it now gives the current ones.

### 0.23.0 - 2026-12-02

**The Mars surface delivered price moves, $186,307 → $140,732/kg (-24.46%).
Data contract 1.31.0 → 1.31.1: notes only, no table value moved.** Every
other destination's delivered price, and every downleg, is unchanged.
spacevalue reads `delivered_cost_usd_per_kg("mars_surface")` and re-prices
with it.

- **One mass boundary for a Mars landing** (General_Research rc-981). The
  0.30 survival fraction is entry-to-rover (MSL 28.5%, Perseverance 30.5%),
  so it already discards the descent stage, but the chain then charged a
  separate 800 m/s burn on a lander stage. That burn is gone: the chain is
  TMI, then entry. LEO mass per kg landed 10.606 → 8.472. Recalibrating the
  fraction to entry-to-powered-descent-vehicle instead would need a
  powered-descent-vehicle mass no registered source gives.
- **What an entry discards is priced as what it is made of** (rc-982).
  `ENTRY_SYSTEM_USD_PER_KG` charged the TPS row ($50,000 per kg of TPS) on
  all 2.92 kg discarded per kg landed, 78% of the old price. It is now a
  blend per kg discarded: 0.10 TPS at the TPS row, 0.28 structure at the
  return-capsule row, and the rest, propellant, engines and avionics, at the
  expendable-upper-stage row: $49,976. The shares are the two 20 t designs
  in Dwyer Cianciolo et al. 2020 (NTRS 20200002905, Table 5 p. 10), rounded.
  New: `MARS_EDL_TPS_SHARE`, `MARS_EDL_STRUCTURE_SHARE`,
  `MARS_EDL_OTHER_SHARE`. Nearly all of the move comes from rc-981; the rate
  moves 0.05%.
- **The old chain reproduces.** `delivered_cost_usd_per_kg`,
  `delivery_mass_ratio` and `delivery_hardware_usd_per_kg` take `legs`,
  which replaces a destination's chain, and the cost functions take
  `entry_usd_per_kg`. `legs=DELIVERY_CHAINS_BEFORE_V0230["mars_surface"]`
  with `entry_usd_per_kg=ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230` gives back
  every v0.4.0-v0.22.0 Mars surface price bit for bit, alongside the
  arguments the earlier releases already needed.
- **Notes.** The "Mars entry → surface (retroprop)" delta-v row says no chain
  flies it; the TPS, return-capsule, surface-lander and expendable-stage cost
  rows say which share of a Mars entry each prices. The comment on
  `TUG_ISP_S` re-measures the 452 s swap at Mars surface: +0.54%, was +3.65%.

### 0.22.0 - 2026-12-02

**Data contract 1.30.0 → 1.31.0: three propulsion rows move; about fifty
General_Research candidates label, scope or cite notes.** Every other
non-notes cell is unchanged.

- **Electrospray** Isp 2,500 → 1,650 s, efficiency 0.65 → 0.18, 10,000 →
  4,444 kg/N: TILE-3's rated 450 µN, 1,650 s at 20 W, and its 2 kg wet module
  (rc-955, rc-956). **FEEP** Isp 6,000 → 5,000 s, efficiency 0.60 → 0.20, one
  of Krejci et al.'s paired operating points (rc-953). Both efficiencies are
  now computed from a cited thrust, Isp and input power. **Direct fusion
  drive** fuel $1M → $9.0M/kg, Galea et al.'s 3He and deuterium assumptions at
  a 1:1 fuel ratio (rc-575).
- **Labelled as scenarios, with their comparators** (values kept): beneficiation
  energy, autonomy NRE, power-system specific mass, FAA licensing, bound-water
  energy, regolith handling band, mining-rig life, processing-plant throughput
  (the unsourced 1,000x smelter claim is no longer offered as evidence), launch
  insurance, station-keeping, dust allowance, MLI, New Glenn 9x4 and H3 (30)
  price bands, light-gas gun payload and price, iodine and PPT thruster masses,
  lithium MPD mass and tank state, RTG specific power, GEO's dark period,
  the lunar rows' Earth range, the polar-ridge illumination and Mars surface
  irradiance (rc-291, 294, 320, 335, 347, 383, 409, 520, 522, 535, 536, 538,
  539, 573, 588, 868, 876, 898, 945, 951, 952, 968, 969, 991, 1006).
- **Corrected statements**: HARP's projectile was 185 lb (84 kg), not 180 kg
  (rc-793); Skylon's 2015 claims, 2019 precooler test and unachieved DEMO-A
  test are separated (rc-794); the arcjet anchor is MR-509 1.4 kg / MR-510
  1.6 kg with cable (rc-958); the antimatter note now gives the $62.5 trillion
  per gram the cell holds (rc-540); dust hazards are restated to what Apollo
  12, InSight and Hayabusa2 showed (rc-990); the bound-water arithmetic is
  2,433 Wh/kg, not 2,440 (rc-588); the RTG crossover is a no-eclipse mass
  equality, not a selection (rc-946); teleoperation is degraded by delay, not
  stopped at a light-second (rc-899); Juno's figures and the r² factor are
  scoped (rc-943); Opportunity's 99% was 2007 direct sunlight (rc-1007).
- **Configuration and accounting scope**: Vulcan VC4/VC6 LEO figures are the
  long-Centaur cases beside the standard fairing (rc-998); 6 g is a screening
  default (rc-1025); the DSN rate is per aperture-hour, before contact
  overhead (rc-913); the ISRU plant band's two ends have different mass
  boundaries (rc-893); the berthing-adapter heritage is scoped (rc-1016); the
  depot-flight comparators are counted correctly (rc-355); Falcon Heavy's
  63.8 t prospectus figure is not tied to side-core recovery, so 30 t stays
  (rc-408); RP-1 and methalox keep their values beside DLA and DLR
  comparators (rc-312, rc-329).
- **`build_manifest.json` names its fuel prices** (rc-874): `fuel_quotes`
  is `reference`, `live`, or a snapshot with its name and checked sha256, so
  two builds with one stamp and different fuel prices no longer write the
  same manifest. `quotes.snapshot_sha256` is new.

### 0.21.0 - 2026-12-02

**Data contract 1.29.0 → 1.30.0: thirteen General_Research candidates move
values.** Each row's note says what it held before and why it moved.

- **Launch prices.** Neutron $52.4M [$50M, $55M] target → $70M published,
  Rocket Lab's 9 Nov 2026 base price, $5,385/kg to LEO (rc-618). Alpha $16.2M
  [$15M, $17.6M] → $19M, the Alpha Payload User's Guide v5.2's dedicated price
  (rc-322). Neither is an anchor candidate; the LEO anchor is unchanged.
- **Sea Dragon** LEO 550,000 → 508,477 kg, Aerojet's 1,121,000 lb expendable
  payload (NASA-CR-52817, Table II-A-1); its GTO and escape cells are labelled
  unsourced scenarios (rc-789).
- **Propellant components.** LOX $0.37 → $0.327/kg, DLA's FY2026 price for the
  same NSNs (rc-311); MMH $100 → $483.03/kg and N2O4 $35 → $210.61/kg, DLA's
  FY2026 standards in place of an FY20 list nobody can find (rc-326), so MMH/NTO
  is $313.41/kg and every NTO blend moves; iodine $60 → $73/kg, the USGS 2025
  crystal spot average (rc-292); HTP-98 $5 → $65/kg, Epic Aerospace's listed
  98% HTP price, shipping excluded (rc-319). Every LOX, NTO and HTP blend moves
  with its components.
- **Mercury ion** Isp 3,000 → 4,200 s, SERT-II's flight thruster (rc-758).
  **FEEP** first flight 2016 → 2018, the IFM Nano demonstrator (rc-954).
- **NRHO → low lunar orbit** duration 0.01 → 0.00137 yr, Whitley & Martinez's
  0.5 day (rc-691).
- **65803 Didymos**: ESA NEOCC's MJD 61200 orbit, 1.0133 / 1.6427 / 2.2721 AU
  (rc-931); primary mass 5.28e11 → 5.257e11 kg (DART-era binary less
  Dimorphos) and radius 390 → 365 m, the volume-equivalent primary (rc-883).
- **Phobos** radius 11,267 → 11,080 m, Ernst et al. 2023's equivalent-volume
  sphere; gravity and escape speed follow (rc-587).
- **Delivered prices** move by under 0.001% through the tug's hydrolox fuel.
  `tug_fuel_usd_per_kg=TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210` reproduces the
  v0.16.0-v0.20.0 chains; the downleg chains are unchanged.
- **Fixed: live HTP / RP-1 price.** The row had a heating-oil proxy but no
  `_LIVE_BLENDS` entry, so a live build priced the whole mixture at the
  kerosene quote ($1.43/kg on the 2026-10-17 seed). It now blends the quote
  into the fuel eighth only ($57.05/kg on the same seed), and a test fails on
  any proxied bipropellant missing from `_LIVE_BLENDS`.

### 0.20.0 - 2026-12-02

**Data contract 1.28.2 → 1.29.0: two launch-vehicle fields move, both
corrections of fact.** No price, payload or derived figure moved.

- **Eclipse (MLV) `core_propellant`** methalox → kerolox (rc-922): Firefly's
  propulsion block and the joint Northrop Grumman / Firefly data sheet (p. 2)
  both give LOX / RP-1. A consumer grouping by propellant now finds Eclipse
  under kerolox.
- **Vulcan Centaur VC6 `first_flight_year`** blank → 2026 (rc-997): V-012, a
  VC6L, launched on 15 Nov 2026 and failed to deliver its satellites to orbit
  (ULA). The column records the first launch, successful or not; the note
  says the flight does not demonstrate the VC6S high-energy payloads, and
  TRL 8 stays a judgement.

### 0.19.2 - 2026-12-02

**Data contract 1.28.1 → 1.28.2: eight General_Research launch-vehicle
candidates. No value moved.** Only `notes`, comments, CITATIONS.md and the
stamps changed.

- **Vulcan VC2, VC4, VC6** (rc-996): the escape endpoints are the User's
  Guide Table 2.2.5-1 TLI (C3 -2) and C3 +20 cases; the table has no C3=0
  case, so the centre and its $/kg are a composite of two energies.
- **Ariane 6 A62 and A64** (rc-1011): the high ends are the manual's
  lunar-transfer case; its Earth-escape case (2,600 / 6,900 kg at C3 6.25) is
  named beside them, and neither low end has a matched source.
- **Ariane 6 fleet** (rc-1012): ten flights through VA271 (24 Nov 2026), a
  fleet count; VA262 deployed its satellites but missed its third Vinci boost
  and capsule releases.
- **H3 fleet** (rc-1000): 2 failures in 10 launches through F10, test flights
  included; F8 was an H3-22S, its payload support structure damaged.
- **H3 (30)** (rc-999): the 4 t is the H3-30S design rating to 500 km SSO,
  and F6 was a JAXA test flight outside MHI's launch services.
- **Eclipse** (rc-923, rc-924): the data sheet's 2,300 kg TLI is a design
  rating and the 2,000 kg low end a scenario; the fairing stays blank, but its
  reason now cites the data sheet's dimensioned envelope and the 110-145 m3
  sensitivity rather than saying only the diameter is published.
- **Saturn V** (rc-1022): the escape band is lunar transfer, 43,500 kg
  (NASA) to Apollo 17's 48,609 kg spacecraft at S-IVB cutoff (AS-512
  Table 16-7).

### 0.19.1 - 2026-12-02

**Data contract 1.28.0 → 1.28.1: twelve General_Research citation candidates.
No value moved.** Only `notes`, comments, CITATIONS.md and the stamps changed.

- **Ceres** (rc-875): the mass is the PDS Small Bodies Node target context
  v1.2 and the radius the Dawn Final equivalent sphere (Raymond & Roatsch,
  Table 1); Russell et al. 2016 stays as the earlier comparison.
- **Bennu and Ryugu distances** (rc-932, rc-933): Lauretta et al. 2015 Table 2
  (JPL solution 85) and Wada et al. 2018 Table 1, each rounded; flux is at the
  semimajor axis and the Earth range is a geometric upper bound.
- **Eros** (rc-890): the radius is the sphere of Yeomans's 2503 km3 volume;
  the derived gravity and escape speed are nonrotating-sphere benchmarks, the
  gravity 14% above Thomas et al.'s local maximum.
- **Didymos** (rc-884): Hera's 6 November 2026 stereo pair replaces the
  "arrives in 2026" forecast.
- **Long March 10B** (rc-882): CNSA and CASC's Chen Muye replace Wikipedia
  for the 16 t (200 km) and 11 t (900 km, 50 deg) ratings.
- **Pallas-1** (rc-907, rc-908): the 5 t is the 2023 guide's Table 1 figure,
  with no altitude; its 700 km SSO projections (1,610 / 1,961 kg) sit beside
  the unmatched 3 t; the fairing cites Fig 6(b), PDF p. 4, and names the
  3,350 mm option (34.8 m3).
- **Ceres-1 fairing** (rc-906): the 3.41 m3 is the s09 single-satellite
  layout, PDF p. 11; s05 stays as the calibration source.
- **Tianlong-3** (rc-925): 17 t is the low end of Space Pioneer's 17-22 t LEO
  design range; 10-17 t to 500 km SSO is the current specification.
- **Electrospray** (rc-957): EMI-BF4 is TILE-3's propellant; ST7-DRS, the
  class heritage, flew EMI-Im with field-emission cathode neutralisers.
- **Lithium MPD** (rc-967): the 150 and 200 kW points are the MAI thrusters',
  not Princeton's; Tikhonov et al. (IEPC-97-117) added.

### 0.19.0 - 2026-11-19

**Data contract 1.27.9 → 1.28.0: six values move, by the owner's decisions on
General_Research candidates, and one row is added.**

- **Bottled-gas densities** are the reference equations of state at 293.15 K
  (CoolProp 8.0.0): argon 0.300 → 0.3135 kg/L at 18 MPa (rc-816), krypton
  0.550 → 0.872 at 18 MPa (rc-857), nitrogen 0.250 → 0.302 at 30 MPa (rc-858),
  xenon 2.000 → 1.868 at 10 MPa (rc-859). The COPV per litre is unchanged, so
  the tank fraction moves inversely (argon 22.9% → 22.0%, krypton 12.5% → 7.9%,
  nitrogen 45.9% → 38.0%, xenon 1.91% → 2.05%), and so does the cost per litre.
- **Drilling / excavation energy** 200 [50, 500] → 5.7 [0.003, 7.4] Wh/kg,
  terrestrial drilling + blasting + digging (DOE 2007) with loose-simulant
  and all-extraction ends (rc-027).
- **New row, Regolith handling & transfer energy**, 24.2 [0.86, 24.5] Wh/kg of
  regolith extracted: what the old excavation figure carried besides digging,
  priced on its own (DOE diesel materials handling; Arumugam et al. 2026; Giel
  et al. 2025). Crushing and separation stay in the beneficiation row. A
  consumer that reads only the excavation row now charges 5.7 where it charged
  200, and must add this row to keep handling in its energy budget.
- **Kuaizhou-11** keeps $12.2M; its note cites Xinhua 2018's below-$10,000/kg
  quote as the ceiling, the FAA 2017 $15M estimate beside it, and drops the
  Wikipedia citation (rc-202). Notes only.

### 0.18.9 - 2026-11-19

**Data contract 1.27.8 → 1.27.9: the NEXT-class mass note cites what each
figure is. No value moved.** Only `notes` and the stamps changed.

- **Electric thruster + PPU specific mass** (rc-865): the 12.7 kg is NEXT PM1
  bare (13.5 kg with harnesses; Oleson & McGuire, pp. 37-38) and NEXT-C is
  ~14 kg (Fisher et al., Table 1); the PPU's 34.5 kg is NTRS 20205004248
  Table 2, with its 7.4 / 7.0 kW output labels. None covers the row's gimbals,
  feed, tankage and thermal, so 8 [5, 15] kg/kW is an estimate. The PPU row's
  NEXT-C check names the 12.7 kg as PM1's.

### 0.18.8 - 2026-11-19

**Data contract 1.27.7 → 1.27.8: seven General_Research candidates. No value
moved.** Only `notes`, CITATIONS.md and the stamps changed.

- **CITATIONS.md** gains Mirtich (NASA TM-83489, rc-852), Whitley et al. 2017
  (GLEX-2017-3.2A.1, rc-853), Babic et al. (NASA-CR-195527, rc-854), the ACRV
  report (NASA-CR-186677, rc-861), CoolProp and the three equations of state
  behind the gas-density comparisons (rc-860), and Cannon, Gialich & Acain
  2023 (rc-863).
- **ALICE**: both components are a prospective asteroid feedstock, an
  assumption, not a demonstrated route (rc-863).
- **Electric propulsion cost**: after the NEXT-C and AEPS contract review, the
  $10-15M per-string anchor stays an unsourced judgement and the $1.5M/kW is a
  scenario (rc-299).

### 0.18.7 - 2026-11-19

**Data contract 1.27.6 → 1.27.7: thirteen General_Research method candidates,
answered by labelling and bracketing. No value moved.** Only `notes`,
comments and the stamps changed.

- **Bottled-gas densities** (rc-686 to rc-688): none of krypton's 0.550,
  nitrogen's 0.250 or xenon's 2.000 kg/L matches its reference equation of
  state at 293.15 K (CoolProp 8.0.0: 0.872, 0.302 and 1.868). Each is labelled
  a scenario, with the temperature it would need and the tank fraction at the
  EOS density. The values wait for review.
- **Direct fusion drive and antimatter densities** (rc-689, rc-690): 0.100 kg/L
  is a scenario with no defined propellant state, and the tank fraction is
  bracketed at 0.05 and 0.20 kg/L.
- **Space Shuttle band** (rc-578): a deliberately mixed-boundary
  illustrative interval; $972M is its geometric midpoint, and reference_year
  is the row's vintage.
- **SLS bands** (rc-619): vehicle production plus ground systems per launch,
  not a launch-service price; endpoints traced and left in report-year
  dollars.
- **Fairing estimates** (rc-436): each estimated volume now carries the
  calibration spread (0.27-0.63 fill) as a range in m3.
- **Relay $/Mbit, lander $/kg, ore restraint, recovery batch, lunar TEI**
  (rc-298, rc-300, rc-821, rc-740, rc-741): scenarios with their basis gaps
  stated and sensitivities given.

### 0.18.6 - 2026-11-19

**Data contract 1.27.5 → 1.27.6: eighteen General_Research citation
candidates. No value moved.** Only `notes`, comments, CITATIONS.md and the
stamps changed.

- **CITATIONS.md gains full references** for reports the notes already cited:
  NASA OIG IG-24-001 (named; it was "Oct 2023 audit"), IG-24-015, IG-26-004
  and IG-20-012; Oleson & McGuire's COMPASS report and Fisher et al.'s NEXT-C
  status paper; Moran (NASA-TM-103730); Beaurain et al. (NTRS 20030066115);
  Parcero et al.'s entry-vehicle guide; Rumerman, NASA SP-2009-4012; four
  IEPC papers behind VASIMR and MPD; Leucht, Prater & Vetcha; ESA's ExoMars
  factsheet; the H-IIA and H3 price sources; and ULA's Vulcan Cert-1 page
  (rc-826, 828 to 834, 839, 840, 844 to 846).
- **Solar sail**: NEA Scout separated from SLS but its sail deployment was
  never confirmed; each milestone names its source (rc-837).
- **Beamed laser-thermal**: 900 s is a scenario; the 2022 McGill study assumes
  3,000 s and the Kare attribution had no publication behind it (rc-842).
- **Proton-M**: the 4,300 kg escape payload is the ExoMars 2016 TGO plus
  Schiaparelli stack, 4,332 kg including fuel (rc-838).
- **Vulcan VC2**: the maiden-flight note cites Cert-1 (rc-843).
- **Hydrolox ISRU comment**: Moran's figures as the report gives them; the
  "2 MW at 280 kg/hr" pair is not in it (rc-836).

### 0.18.5 - 2026-11-19

**Data contract 1.27.4 → 1.27.5: five General_Research citation candidates. No
value moved.** Only `notes`, comments, CITATIONS.md and the stamps changed, and
a build now writes `build_manifest.json` beside its tables.

- **Ariane 6 (A64)**: the €115M is a target in 2014 economic conditions, not a
  2018 estimate (Assemblée nationale report no. 1438), converted without
  escalation; the low end has no range method; the $130M transition price and
  Euronews are comparators (rc-700).
- **NRHO as the cheaper depot** is a model judgement: Whitley et al. 2017's
  staging-orbit trade is for a crewed landing architecture, not a depot cost
  ranking (rc-810).
- **Cryocooler band**: 2.0-15.0 kg/W is a scenario, outside Nugent's 4.7-35.5
  kg/W acceptance points at its low end (rc-812).
- **Contingency**: the config comment no longer calls 20% industry standard or
  35-50% the first-of-kind band; the row's comparators are named (rc-813).
- **`build_manifest.json`** names the package release, data contract and
  catalog date of a build, which CITATIONS asks a user to cite (rc-773).

### 0.18.4 - 2026-11-18

**Data contract 1.27.3 → 1.27.4: twenty-eight General_Research citation
candidates. No value moved.** Only `notes` (51 rows), comments, CITATIONS.md,
README.md and the stamps changed; every value column of the six tables and the
summary sample is identical to 1.27.3. Rebuilt on the recorded reference
platform.

- **Every row now says the two dials it inherits**: a row with
  `dv_penalty_factor` 1.5 calls it a scenario proxy beside Woodcock's
  Earth-escape anchor (rc-361), and a row with a tank-class multiplier names it
  and calls base and multiplier scenarios (rc-585, rc-586). Only the Shuttle ET
  anchor of the 0.025 kg/L base is sourced (NASA SP-2009-4012).
- **Scenario labels with comparators**: the upper-stage and tank costs
  (rc-421), the TPS $/kg form (rc-422), sample recovery (rc-718), transfer loss
  (rc-680), the 20 K cryocooler band (rc-701), the ISRU flat fee (rc-435), the
  downleg capsule fraction (rc-598), the NEA → NRHO duration (rc-544), the
  aerocaptured NEA return (rc-694), GTO → GEO's 28.5 deg (rc-604, spacecost
  half), the 9,400 m/s ascent (rc-766), LH2 and water prices (rc-576, rc-577),
  and the HTP / RP-1 320 s (rc-525).
- **Electric thrusters**: xenon's 54 kg/N is NEXT PM1's, a predecessor proxy
  (rc-656); krypton's ratios to xenon are assumptions (rc-658); argon Hall,
  water ion, water resistojet, VASIMR and MPD performance are mission-model
  scenarios beside their measured comparators (rc-657, rc-659, rc-660, rc-661,
  rc-774).
- **Corrections**: Pale Blue's 2023 flight was a resistojet and its water ion
  first flew in 2025 (rc-659); VX-200SS's endurance record is 88 hours, not 100
  (rc-661); no RIAME MPD test is sourced (rc-774); Ryugu's returned water is
  structural OH, cited to Yokoyama et al. 2023 (rc-545); Didymos's mass and
  radius are estimates (rc-596); ssoBFT is quoted in two NEA notes, so the
  licence statements now say so and CITATIONS lists Berthier et al. 2023
  (rc-767).
- **A value finding, not applied**: supercritical argon at 293.15 K / 18 MPa is
  0.3135 kg/L on the Tegeler, Span & Wagner equation of state (CoolProp 8.0.0),
  4.5% above the stored 0.300; the comment records it, and the value goes to
  review (rc-679).

### 0.18.3 - 2026-11-18

**Data contract 1.27.2 → 1.27.3: twenty-one General_Research citation
candidates in launch-vehicle notes. No value moved.** Only `notes`,
CITATIONS.md §1 and the stamps changed; every value column of the six tables
and the summary sample is identical to 1.27.2. Rebuilt on the recorded
reference platform. Each candidate asked for the source behind a price or
payload, or for it to be called a scenario; none found a like-for-like
source, so each note now says which it is.

- **Price bands said as scenarios**: Tianlong-3, Zhuque-2E, Zhuque-3,
  Hyperbola-3, Soyuz-5, Nova, Eclipse, Long March 5 and Terran R's upper end
  (rc-543, 547, 548, 549, 550, 551, 552, 592, 616).
- **Targets said as scenarios**: SpinLaunch Orbital, Skylon and Sea Dragon
  (rc-556, 557, 558); the lunar mass driver and both elevators are annual
  costs against annual throughput, so their $/kg is per kilogram of a year's
  throughput, not a launch price (rc-559, 560, 561).
- **Partly traced**: SSLV's Rs 30 crore to K. Sivan (2019), not the Rs 35
  crore end (rc-553); Ceres-1's $4.5M against the CEO's earlier $4M, and its
  400 kg against today's 420 kg (rc-613, 614).
- **Payloads without a matched source**: Zhuque-3's 8 t beside LandSpace's
  current 12.5 / 18.3 / 21.3 t (rc-611); LVM3's 8,940 kg centre (rc-612);
  Long March 8A's 3,500 kg GTO, a scenario proxy (rc-703).

### 0.18.2 - 2026-11-18

**Data contract 1.27.1 → 1.27.2: fifteen General_Research citation
candidates, environments and propellants. No value moved.** Only `notes` in
14 rows, comments, CITATIONS.md and the stamps changed; every value column
of the six tables and the summary sample is identical to 1.27.1. Rebuilt on
the recorded reference platform.

- **Eclipse fractions said for what they are** (rc-742 to rc-747, rc-751,
  rc-752): NRHO's 0.01 is one sub-90-minute lunar eclipse per 6.56-day
  orbit (NASA/TM-2020-220481); low lunar orbit's 0.40 the zero-beta case,
  0.3945; Sun-Earth L2's 0 excludes Earth and Moon shadows; Mars surface's
  0.50 a mid-latitude mission's (Rucker 2024); Phobos's a surface night
  without Mars eclipses; the Mars 1-sol, Venus and Mercury fractions are
  scenarios, the last two beside Magellan's and MESSENGER's orbits; and the
  0.50 shared by eleven small bodies is an equatorial, no-tilt scenario
  beside Vesta's 0.363-0.566.
- **Distance bands** (rc-748 to rc-750): the low-dv NEA, main-belt and
  Trojan bands are this table's scenario bins, not population summaries.
- **Propellants**: LH2, LOX and liquid argon densities cited at their
  normal boiling points (IMO MSC.420(97); NIST S 7101.52) (rc-674);
  methalox's "ISRU-makeable on Mars" scoped to a Mars-analog bench test
  (Muscatello et al. 2013) (rc-663); CO / LOX's asteroid route to Ganguly &
  Saxena's equilibrium estimate (rc-662); crude oil's 0.870 kg/L flagged
  as unsourced, and its "~32 API" against CL=F's 37-42 API (rc-671).
- **Wording**: the methalox note no longer says Zhuque-2 F1 was a launch "to
  space"; no source here establishes that.

### 0.18.1 - 2026-11-18

**Data contract 1.27.0 → 1.27.1: seventeen General_Research citation
candidates in launch-vehicle notes. No value moved.** Only `notes` in 16
rows, CITATIONS.md §1 and the stamps changed; every value column of the six
tables and the summary sample is identical to 1.27.0. Rebuilt on the
recorded reference platform. Where a candidate questioned `price_basis` or
`reference_year`, the note now says what the figure is and the field is left
for a value review.

- **Payloads cited to the manufacturer or agency, with their orbit**:
  Long March 2C (CASC, rc-717), Long March 2D (FAA AST 2018, rc-719),
  Zhuque-2E (LandSpace, rc-714), Epsilon S (a JAXA requirement, not a
  service rating, rc-716), Minotaur IV's high end (FAA AST 2010, no orbit,
  rc-193). Jielong-3's 1,600 kg LEO rests on Wikipedia alone; the official
  rating is 1,500 kg to 500 km SSO (rc-715). Pallas-1's orbit ratings have
  no primary source (rc-713).
- **Prices said for what they are**: Proton-M's $65M is FAA AST's 2018
  estimate (rc-724); Soyuz-2.1b's $48.5M a nominal 2018, non-variant proxy
  (rc-620); Spectrum's €10,000/kg a 2022 target (rc-521); Falcon Heavy's
  $100M a 2026 estimate on a 2022 anchor (rc-554); Vega C's €48M one
  institutional contract and its band a scenario (rc-720); Minotaur IV's
  band mixed-year (rc-617).
- **Concepts**: the lunar mass driver built at MIT and shown at Princeton
  (rc-790); the Earth elevator's figures unsourced (rc-791); M5 dropped
  from the lunar elevator (rc-792); SpinLaunch's orbital design, suborbital
  record and 2026 status separated (rc-795).

### 0.18.0 - 2026-11-18

**Data contract 1.26.2 → 1.27.0: `first_flight` is defined, and three
propellant rows move in that column only.** It is now the year of the first
launch or flight of a vehicle using that propulsion, successful or not, as
`first_flight_year` is for a launch vehicle (General_Research rc-760 to
rc-764; the definition is the owner's). No code reads the column, so no
cost, delivery chain or summary value moves: in every table and the summary
sample only `first_flight` (three rows), `notes` (five rows) and the stamp
differ from 1.26.2. The summary was rebuilt on the recorded reference
platform (Python 3.13, numpy 2.5.4, pandas 3.1.1).

- **methalox 2023 → 2022**: Zhuque-2 Mission F1, its first launch; F2 in
  2023 was the first LOX/LCH4 rocket to orbit (LandSpace) (rc-760).
- **HTP monoprop 1949 → 1951**: the de Havilland Super Sprite's flight
  trials; 1949 was its first firing (Science Museum Group 1962-104)
  (rc-762).
- **Water resistojet 2022 → 2019**: JAXA's AQT-D, deployed from Kibo in
  November 2019. HYDROS-C electrolyses water and is not this row's
  technology; AQUARIUS's paper is Sekine et al., not Asakawa et al.
  (rc-764).
- **Kept, with the event named**: HTP / RP-1 1969 is Black Arrow's R0 trial,
  not R1 (rc-761); the hydrazine arcjet's 1993 is Telstar 401's
  first-generation arcjets, and the MR-510 on A2100 came later, from 1996
  (rc-763).

### 0.17.3 - 2026-11-18

**Data contract 1.26.1 → 1.26.2: fourteen General_Research citation
candidates. No value moved.** Only `notes` cells, code comments, CITATIONS.md
and the stamps changed: every value column of the six tables and the summary
sample is identical to 1.26.1. The summary was rebuilt on the recorded
reference platform (Python 3.13, numpy 2.5.4, pandas 3.1.1), and its hash
moves with the stamp column only.

- **Component densities cited with their conditions** (rc-673, rc-675 to
  rc-678, rc-808), in a comment above `_COMPONENTS` and in each row built on
  them: RP-1, N2O4, MMH, hydrazine and UDMH from DoD Manual 4145.26 at 20 C
  (UDMH's third decimal has no source); LCH4 as pure methane at 111.6 K
  (IMO MSC.420(97)); HTP-98 at 25 C (NASA NTRS 20030020732); Aerozine-50 as
  the top of TM-X-53859's specific-gravity range; iodine as the solid at
  25 C (WHO).
- **Iodine's 2,000 s is a scenario** on Busek's full-scale Hall target
  (NASA/TM-2015-218829, rc-807).
- **Corrections:**
  - ATS-6 flew cesium, not mercury; SERT-II's mercury thrusters are cited
    (rc-757).
  - The PPT row drops "the oldest electric propulsion in service" and the
    unsourced Hall comparison; its 0.08 is EO-1's flown 8% (rc-759).
  - TLI → NRHO's 450 m/s is the top of Benson, Asher & Reese's 400-450;
    Whitley & Martinez give no TLI-to-NRHO figure (rc-683).
  - ALICE's 210 s is the flight estimate from ground tests, not an
    in-flight measurement (rc-755).
- **Sources for named examples**: PRISMA's LMP-103S (rc-756), and TAGSAM,
  Philae, InSight's mole and Curiosity's drill beside the rig trip limit
  (rc-698).
- **Heating oil's 0.845 kg/L is a proxy**: HO=F is NY Harbor ULSD at 60 F,
  and the matching 0.845 is a different IEA product (rc-670).

Five flight-history candidates (rc-760 to rc-764) wait on a definition of
the propellant table's `first_flight` and are not in this release.

### 0.17.2 - 2026-11-18

**Data contract 1.26.1, unchanged: ten General_Research citation candidates,
and nothing a build produces moves.** CITATIONS.md and comments in
`units.py` and `delivery.py` only; both parse to the same AST, and
`reference/` is up to date without regenerating. Each candidate asked for
the full reference behind something the code already uses.

- **Constants** (rc-667, rc-668, rc-669): `G0_M_S2` is the 3rd CGPM's
  conventional g_n, not a local gravity; the gallon is NIST HB 133's exact
  3.785 411 784 L and the barrel the 42-gallon petroleum barrel of NIST SP
  811 B.9, written out as the exact decimal because the float product lands
  one ulp lower; the Stefan-Boltzmann constant behind 278.3 K is CODATA 2018
  (NIST SP 959) to ten digits.
- **Downleg TPS** (rc-739): 0.15 is a scenario whose denominator is cargo
  plus capsule, 0.165 kg of TPS per kg delivered; Dec & Braun 2006 give the
  entry-speed sensitivity as thickness (PICA 31% thicker from 11 to 14 km/s),
  which no row here can turn into mass.
- **Full entries** for Boyce's AJ10-137 chapter and Cuffe & Jacobs 1970
  (Aerozine-50's rated 314.5 s against AEDC's injector measurements,
  rc-754), Navard 1993 and Jacklin 2019 (two different populations, neither
  a deep-space MTBF, rc-753), Stackpoole et al. 2013 (PICA heritage, no
  cost, rc-783) and Krog & Berstad's preprint (a ground terminal, rc-785).
- **The 0.17.1 comparator groups** in §1 and §4 become one row per source
  with title, date and link (rc-805, rc-806).

### 0.17.1 - 2026-11-12

**Data contract 1.26.0 → 1.26.1: thirty-two General_Research citation
candidates. No value moved.** Only `notes` cells in 32 rows, two code comments,
CITATIONS.md and the stamps changed. Every value column of the six tables and
the summary sample is identical to 1.26.0. The summary was rebuilt on the
recorded reference platform. Each candidate asked for the source behind a
number, or for the number to be called a scenario. None found a like-for-like
source, so each note now says which it is and names the nearest comparator.

- **Launch price bands said as scenarios**:
  - Long March 7, 6A, 8A, 10 and 10B, Pallas-1, Kinetica-1 and Long March 9
    (rc-474, 475, 479, 487, 488, 499, 503, 504).
  - The proxies behind Long March 2C and 4C, Soyuz-2.1a and Nuri (rc-476,
    505, 502, 506).
  - Epsilon S beside NewSpace Index and FAA AST, and Ariane 5 ECA's band
    called a vehicle cost (rc-477, 478).
  - Ariane 62 beside ESA's €82.07M Sentinel-1D award (rc-457).
  - StarTram beside Powell, Maise & Rather's $43/kg (rc-486).
- **Vulcan VC6**: the $150M end has no build-up (rc-500), and the first VC6
  is V-012, a VC6L, scheduled for 13 Nov 2026 (rc-501).
- **Corrections**:
  - Li / F2 / H2's 542 s is the theoretical maximum (NASA-CR-72325), not a
    measurement; the firings reached about 509 s (NASA-CR-110530) (rc-485).
  - Main belt → Earth return no longer cites Taylor 2018, which computes the
    outbound leg only (rc-515).
- **Scenario labels with comparators**:
  - Mining success, first-of-kind and mature, spacecraft MTBF and launch
    reliability (rc-451, 493, 494, 495).
  - Return capsule, depot handover and mining payload costs (rc-497, 516,
    517).
  - Krypton Hall's 0.45 efficiency beside NASA-457M (rc-458).
  - Hydrolox and depot boil-off beside Honour et al. and Perrin & Casler
    (rc-490).
  - Vapour-cooled shield and sintered cargo (rc-489, 492).
  - The NEA propulsive return beside Cohen et al.'s NIAC budget (rc-514).

### 0.17.0 - 2026-11-10

**Data contract 1.25.2 → 1.26.0, and three rows move.** Five General_Research
value candidates whose evidence is the same quantity on the same basis.
economicspace and spacevalue see none of this until they repin. The delivery
chains and the transportation summary do not move: every value column of the
summary sample is identical to 1.25.2.

- **DSN time $2,082 → $2,095** per 34-m hour (rc-297): the Rev H $1,792 base
  carried to Sep 2026 CPI-U, x1.1692. A 70-m hour is ~$6,286.
- **Phobos 1.0659e16 → 1.063725e16 kg** (rc-331): Mars Express GM (Guo et al.
  2026) over G. Gravity 0.005604 → 0.005593 m/s², escape 11.238 → 11.226 m/s.
  The radius stays an estimate.
- **16 Psyche 2.29e19 → 2.399e19 kg** (rc-332): Farnocchia et al. 2024 GM.
  Gravity 0.1240 → 0.1300 m/s², escape 165.95 → 169.85 m/s.
- **Mars surface to LMO stays 4,100 m/s** (rc-377): the note now calls it a
  scenario carrying margin. NASA puts 3,950 m/s without reserves and 4,200 with
  a 20% gravity-loss allowance.
- **Water resistojet band 150-220 → 150-234 s** (rc-378): Morren 1992 measured
  234 s in the lab. The band lives in the note; the 190 s value is unchanged.

### 0.16.2 - 2026-11-10

**Data contract 1.25.1 → 1.25.2: thirty-three General_Research value reviews,
annotated, values kept.** Only `notes` cells in 33 rows, CITATIONS.md and the
stamps changed. Every value column is identical to 1.25.1. None of these
candidates offers a like-for-like replacement. Each note now names the
comparator that questions its number, and says why it is not a drop-in, or what
is unresolved.

- **Launch prices**, with transaction and contract comparators:
  - Long March 2D, 3B/E and 12, and Gravity-1 (rc-315 to rc-318).
  - Vulcan VC4, Alpha, Falcon Heavy, New Glenn and Falcon 9 (rc-321 to rc-323,
    rc-328, rc-338).
  - H3-24, Jielong-3, Kuaizhou-11 and the light-gas gun (rc-379, rc-415,
    rc-202, rc-409).
- **Status notes dated forward:**
  - Starship's first orbital flight and NASA's 2028 selection (rc-339).
  - Neutron's 2027 guidance (rc-340).
  - Alpha's 10-K count against its dated Flight 7 (rc-341).
- **Propellant prices** beside DLA FY2026 standards and market composites: argon,
  xenon, HTP, MMH/NTO, GN2 and hydrazine (rc-310, rc-314, rc-319, rc-326,
  rc-327, rc-336). Methalox's 380 s sits beside DLR's modelled Raptor 2 RVAC
  (rc-329).
- **Storage, operations and environments:**
  - MLI areal mass (rc-320), flywheel Wh/kg (rc-416) and the depot tanker count
    (rc-355).
  - Insurance (rc-294), relay costing (rc-298), the EP string cost (rc-299) and
    lander cost (rc-300).
  - Rig service life (rc-347) and plant throughput (rc-383).
  - The lunar polar ridge (rc-335) and Bennu's radius (rc-333).

Eleven value candidates that do propose a replacement number are not in this
release: rc-027, 291, 292, 297, 311, 312, 331, 332, 377, 378 and 408.

### 0.16.1 - 2026-11-10

**Data contract 1.25.0 → 1.25.1: thirty-two General_Research citation and
wording candidates. No value moved.** Only `notes` cells, code comments,
CITATIONS.md and the stamps changed. The summary hash moves with the stamp
column only, and was rebuilt on the recorded reference platform (Python 3.13,
numpy 2.5.4, pandas 3.1.1). Each row keeps its value. The notes now cite the
comparator and say whether the value is a scenario, an estimate or a proxy.

- **Corrections:**
  - The aerocapture row's "~4 km/s" saving is now unsourced, not asserted
    (rc-293).
  - Mission operations' Dec 2018 sensitivity is $41.8M, not $41.5M (rc-295).
  - The 10 kWe Kilopower mass is a 1,544 kg design estimate, not a flight unit
    (rc-349).
  - The ~150 W/kg roll-out figure is JPL's class estimate, not a ROSA flight
    demo (rc-362).
  - Starlink's krypton claim is narrowed to "first generation" (rc-363).
  - The unsourced Centaur V ~0.08 is gone from the tug comment (rc-359).
  - The lander comment now uses Apollo 10's LM-4 masses, 0.206 (rc-360).
  - The rig-trip note uses Sandvik's machine-specific rebuild intervals
    (rc-365).
  - The 0.58 h dark period is the ISS eclipse, not a deep-space design standard
    (rc-410).
- **Comparators added, values kept:**
  - Li-ion 130 Wh/kg, in both rows (rc-342).
  - The NRHO delta-v (rc-357).
  - The tug's Isp (rc-358).
  - The 1.5 low-thrust penalty (rc-361).
  - Krypton Hall performance (rc-364).
  - Volatile containment (rc-373).
  - Power-system cost (rc-374).
  - Salvage (rc-375).
  - The dark fraction, in both rows (rc-413).
  - The regenerative fuel cell, in both rows (rc-414).
  - COPV PV/W (rc-417).
- **The mining success tally is cited mission by mission** (rc-396 to rc-407).
  The sources back the outcomes, not the 0.85.

### 0.16.0 - 2026-11-04

**Data contract 1.25.0, and the delivery chains move.** Two General_Research
candidates, the two 0.15.0 held back. `tests/test_delivery.py` pins the chains
for economicspace, so its old figures stay pinned and reproduce through named
arguments, and the new ones sit beside them. economicspace and spacevalue see
none of this until they repin.

- **LOX is $0.37/kg, was $0.20** (rc-185): DLA Energy's Aerospace Standard
  Prices FY2025, $335.89 per short ton, in place of the Astronautix / aqua-calc
  figure. Oct-2024 dollars. Kerolox $0.897 to $1.015/kg, hydrolox $1.600 to
  $1.746, methalox $0.243 to $0.377, CO/LOX $0.710 to $0.771. The recorded fuel
  snapshot `fuel-2026-10-17` prices kerolox at $0.690/kg, was $0.571, and
  methalox at $0.325, was $0.192: the quote is unchanged, the LOX in the blend
  is not. Delivered prices
  rise by the tug's fuel: at most 0.003%, $0.87/kg at Mars surface.
  `tug_fuel_usd_per_kg=TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160` reproduces the
  old line.
- **A recovery is one charge per batch** (rc-254): `downleg_cost_usd_per_kg`
  multiplied the $15M ground recovery by the departure mass ratio with the
  capsule and TPS, so one recovered batch was charged $58.4M from Mars surface.
  It now stays at $1,500/kg outside the ratio. Downlegs fall 0.02% (GTO) to
  4.5% (Mars surface, $96,394 to $92,052/kg).
  `recovery_in_mass_ratio=True` reproduces the old charge.

### 0.15.0 - 2026-11-04

**Data contract 1.24.0, and rows move.** Sixty-two General_Research candidates.
The values below move what a Stage 3 build writes, and on repin what
economicspace measures and what spacevalue's delivery chains charge. Neither is
repinned here. Every other candidate listed is a note or a citation. The
delivery chains do not move: rc-185 (LOX) and rc-254 (downleg recovery) would
move them, and `tests/test_delivery.py` pins them for economicspace, so both
wait for that conversation.

- **Costs in 2026 dollars.** Spacecraft development $588.5M to $837.7M (rc-168)
  and mission operations $31.4M to $40.8M a year (rc-169): the rows said 2026
  and held nominal obligations. Both are CPI-U from the spending's dollar-weighted
  centre.
- **A Henry Hub quote is gross heat** (rc-275): 55.533 MJ/kg over 1,055.056
  MJ/MMBtu_IT, 0.05263512 MMBtu/kg, where the 50 MJ/kg was net. A methane price
  from a quote rises 11.07%, so a build from `fuel-2026-10-17` no longer repeats
  economicspace's methalox row of that date. Stored quotes are unchanged.
- **The summary lifts the propellant too** (rc-273).
  `total_usd_per_kg_payload_to_segment_end` is now L(1+p) + cp, not L + cp, the
  whole mass at LEO: Falcon 9 reusable, kerolox, 6,500 m/s goes from $4,258 to
  $29,882. economicspace does not read this table (rc-274, which also corrects
  every place that said it did).
- **Propulsion.** MMH/NTO 336 to 321 s (rc-155), the best hot-fire on record,
  in place of Astronautix; Aerozine-50/NTO 320 to 314.5 s (rc-156), the AJ10-137.
- **Launch vehicles.** H-IIA 204 $90M to a $62-75M band (rc-171), from yen at
  World Bank rates. Long March 8A 10 t to 7 t LEO (rc-209). Vega C 2,250 kg
  (rc-192), Electron 300 kg (rc-194) and Atlas V 551 18,814 kg (rc-189) drop band
  ends no source carries. Soyuz-2.1a's high end 7,460 kg, Vostochny (rc-199).
  Eclipse 3,200 kg GTO (rc-223).
- **Environments.** Moon 7.346e22 kg (rc-131), Mars 6.4169e23 kg (rc-132), the
  fact sheets the notes cite.
- **Notes and citations, no value:** rc-090, 103, 107, 128, 129, 135, 166, 177,
  186, 187, 188, 190, 191, 193, 195, 196, 197, 198, 201, 203, 204, 205, 206, 207,
  208, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 224, 225,
  226, 227, 228, 230, 231, 232. Where a candidate offered a value or a note, this
  took the note, and the choice stays open to a later release.
- **`fuel-2026-10-17` stays as it is** (rc-200). `quotes.py` now says its HO=F
  and NG=F closes are back-solved from economicspace's tables, not market prints.

### 0.14.0 - 2026-10-26

**Data contract unchanged at 1.23.6, and no row moves.** A default build
writes the same CSVs byte for byte. New: fuel prices can come from a recorded
quote snapshot, so a build that uses market prices can be repeated.

- **`spacecost.quotes`**: recorded quotes as committed snapshots, one CSV per
  recording with the close as the source quoted it, and a `SHA256SUMS` file
  that `check_snapshots` holds every snapshot to, in both directions.
  `record_snapshot` writes only finished sessions and nothing unless every
  ticker answered. Not fuel-specific: spacevalue, economicspace's Stage 2 split
  out, records its metal quotes with it.
- **`SpacecostConfig.quote_snapshot`** and `spacecost build --quotes NAME`: a
  build priced from a snapshot is the build those closes would have made live,
  because both paths now go through `prices.fuel_prices_from_quotes`, and its
  `catalog_date` is the day the quotes were recorded. Setting it together with
  `use_yfinance` is refused.
- **`spacecost quotes list | check | record`** on the command line.
- **Two fuel snapshots ship in the wheel.** `fuel-2026-10-17` holds the closes
  recovered from economicspace's Stage 3 tables of that date: for HO=F and
  NG=F exactly one float32 close reproduces every live row bit for bit. Built
  from it, all seven tables equal v0.13.0's live build fed those closes, byte
  for byte. `fuel-2026-10-26` is the first recorded at the time (the closes of
  2026-10-23).
- **The live fetch moved onto `quotes.fetch_closes`**, the one loop for every
  consumer. Its numbers are unchanged; a ticker with no data now prints as
  FAIL rather than WARN.
- `tests/test_consumer_contract.py` names spacevalue as the second consumer,
  with the `spacecost.quotes` names it reads and `say`.

### 0.13.0 - 2026-10-25

**Data contract unchanged at 1.23.6: three names removed, and no row moves.**
`build_catalog()` writes the same CSVs byte for byte. Breaking for a caller of
the removed names, so a minor bump; economicspace moves off them in the repin
that takes this tag.

- **Removed `validate_tables`**, the second name for `validate`. It existed
  because economicspace concatenated its modules into one `master.py` and
  rewrote the word `validate`; that build was retired at its master v1.57.0.
  Use `validate`.
- **Removed `TransportConfig` and `build_transportation_catalog`**, the
  migration aliases for `SpacecostConfig` and `build_catalog`. The modules
  that imported `SpacecostConfig as TransportConfig` use the real name.
- **`tests/test_consumer_contract.py`** is refreshed from what economicspace
  reads at the repin: `validate` in, `validate_tables`, `G0_M_S2` and
  `prices.merge_propellant_prices` out, and `load_storage`, `config` and five
  `spacecost.delivery` names in (one private, `_HYDROLOX`, which the
  verification sheet reads). The field-COUNT test goes: economicspace drops its
  mirrored `TransportConfig` and builds a `SpacecostConfig`, so a new field
  reaches it with no edit. In its place, **every `SpacecostConfig` field must
  carry a help comment**, by the rule economicspace's dashboard scrapes.
- **`test_a_propellant_row_that_omits_its_flag_is_still_banded`**: a
  propellant row with no `propellantless` key stays inside `validate`'s Isp
  band. economicspace's `verify_stage3.py` check 5 held this; it lives with
  the code now.

### 0.12.6 - 2026-10-21

**Data contract 1.23.5 → 1.23.6: seven wording and citation revision
candidates. Two notes now cite the NASA chart their figures come from, and two
stop crediting sources that do not hold their numbers. No value moved.** Only
`notes` cells in `launch_vehicles.csv` (2), `operational_costs.csv` (3),
`environments.csv` (1) and `delta_v_segments.csv` (1), CITATIONS.md and the
`pipeline_version` stamp changed. Each item names its General_Research revision
candidate. I checked every figure against its source.

- **Delta IV Heavy and Atlas V 551** (rc-119, rc-130): both LEO payloads now
  cite Zapata 2017 (NASA, "State of Play", p16, 200 km / 28.5 deg). Delta IV
  Heavy's 28,790 kg matches exactly. The chart's 18,856 kg for Atlas V 551
  sits 6 kg above the row's 18,814-18,850 band. The Delta IV Heavy note now
  says its $440M has no recorded source. It also gives the one registered
  price, the NRO's $336M in 2017 dollars, which includes the EELV Launch
  Capability charge. At the Pegasus row's CPI-U factor (×1.3484) that is
  $453M, 3% above the row. The candidates named p15. The figures are on p16
  of the PDF, the slide numbered 16.
- **Phobos** (rc-133): the note credited 1.0659e16 kg and 11.267 km to the
  Mars Fact Sheet and Willner et al. 2014, but neither prints them. The fact
  sheet gives 10.6e15 kg and axes 13.0 × 11.4 × 9.1 km. Willner, Shi & Oberst
  give a mean radius of 10.993 km and a volume of 5,742 km³. They also quote
  the radio-science GM of 0.7127e-3 km³/s² (Andert et al. 2011), which is
  1.0678e16 kg. The note now says so and labels the row's two values an
  estimate. The mass is within 0.6% of both sources, the radius 1.4-2.5%
  above them.
- **Lunar surface → LEO** (rc-164): the note called the row "LM ascent + plane
  change". It now builds the row from its flown parts: the LM ascent at
  1,847-1,852 m/s, then trans-earth injection on Apollo 8, 10-12 and 14-17 at
  927-1,122 m/s (SP-4029), then a propulsive LEO capture Apollo never flew,
  taken at the TLI magnitude. The parts sum to ~5,930-6,120 m/s, so 5,900 sits
  just below.
- **Sample recovery operations** (rc-092): the note scaled its $15M from
  "$283M / 9 yr", the pre-return plan. It now cites the OSIRIS-REx operations
  actuals the Mission operations row took in 0.5.2: $210.0M over FY2017-FY2023
  and $232.2M through FY2025 (Planetary Society PEBD).
- **Mining payload and Berthing adapter recurring cost** (rc-139): the notes
  credited the $100k-$1M/kg bracket to the Aerospace Corp SSCM and NASA NICM.
  Neither could be read to check, and NICM models instruments, not structures.
  The bracket is now labelled an estimate.
- **CITATIONS.md** (rc-167): the Kleinhenz & Paz 2017 row gains its DOI. It
  also notes that the NTRS copy titles the paper "to Fully Fuel" where the AIAA
  record has "for a Fully Fueled". New rows for Zapata 2017 and Willner 2014.
  The SP-4029 row now also covers trans-earth injection.

### 0.12.5 - 2026-10-21

**Data contract 1.23.4 → 1.23.5: six storage and power revision candidates.
Two notes now rest on NASA test data, and four admit their figure has no
source. No value moved.** Only `notes` cells in `storage_systems.csv` (7),
`propellants.csv` (1) and `operational_costs.csv` (1), CITATIONS.md and the
`pipeline_version` stamp changed. Each item names its General_Research revision
candidate. I checked every figure against the hosted text of its source.

- **Zero-boil-off cryocooler (20 K)** (rc-089): NASA's 20 W / 20 K
  reverse-turbo-Brayton unit measured 91.6 W/W at 14.5% of Carnot (best point
  15.6%). The programme threshold was 80 W/W, which is this row, and the goal
  was 60 (Nugent, Grotenrath & Johnson 2022). The MHTB's Gifford-McMahon cooler
  needed 350 W/W at 4% of Carnot. The old "real machines run 15-25% of Carnot"
  had no source, sat above the best tested point, and gives 56-93 W/W rather
  than the 50-150 band. The band is now called an estimate.
- **Cryocooler specific mass (20 K)** (rc-108): the same test gives 5.5 kg/W
  on a flight-like projection (106.3 kg), against a goal of 4.4 and a previous
  state of the art of 18.7. The row's worked example (~100 kg, ~1.6 kW for
  20 W) matches the test: 19.2 W lifted on 1.76 kW.
- **Fission surface power (Kilopower class)** (rc-088) and **Nuclear electric
  (NEP, xenon)** (rc-115): KRUSTY was a ground test of a 5 kW(thermal)
  prototype for a 1 kWe-class system. Two Stirling converters showed
  electrical conversion in part, so it demonstrated the reactor, not a 1 kWe
  power system (Poston et al. 2020). The NEP row now cites NASA's NEP
  maturation plan (Polzin et al., NASA/TP-20260001499) for its TRL, and for the
  24 kg/kWe threshold and 13 kg/kWe target the row would need. The Kilopower
  note also says neither KRUSTY paper gives the ~1,500 kg flight-unit mass
  behind the 6.7 W/kg.
- **Regenerative fuel cell**, and the RFC sentence in **Energy storage usable
  specific energy** (rc-109): NASA's 100 W demonstration measured 47.4% round
  trip (Bennett, Smith & Jakupca 2020). At a dark fraction of 0.5 the array
  oversize is 3.11× at that efficiency, against 2.11× with a battery. The
  "~4×" saving is on storage mass only.
- **COPV burst performance factor, Multi-layer insulation, Flywheel energy
  storage, Regenerative fuel cell** (rc-110): the NASA reports registered
  against these rows do not contain their figures. The COPV reports give no
  PV/W, the boil-off tests used 18- to 75-layer blankets with no areal
  density, the G2 flywheel is a laboratory module where weight did not matter,
  and the RFC report gives efficiency, not Wh/kg. Each note now says its figure
  is an estimate.

### 0.12.4 - 2026-10-21

**Data contract 1.23.3 → 1.23.4: six more revision candidates, and most of
them make a note admit it has no source. No value moved.** Only `notes` cells
in `operational_costs.csv`, `propellants.csv` and `storage_systems.csv`,
CITATIONS.md and the `pipeline_version` stamp changed. Each item names its
General_Research revision candidate. I checked every figure against the source
text, and fetched the Space Insider article live.

- **Expendable upper stage recurring cost** (rc-170): states each anchor's
  status. "Musk 2018" is a statement with no document, the "~$7M" names no
  source, and Centaur III's ~$30M is unsourced. NASA's Centaur history (SP-2004-4230)
  gives programme costs only, with no price per stage. The tank row, which
  derives from the same $30M, now says so.
- **In-space processing plant throughput** (rc-178): NASA's only published
  in-space processing designs (Kleinhenz & Paz 2017, 2021) run at 7.28-13.3
  kg per year per kg. This row's 100 is 7.5-14 times that, and the note now
  says the value is an estimate. The "terrestrial smelters run 1,000x" claim is
  marked unsourced. **The value is not changed here**: moving it changes
  economicspace's refinery sizing and is your call.
- **Hydrazine pricing** (rc-180): "commercial $75.8/kg (AIAA 2024)" is Space
  Insider (J. Seibert, Jun 2023), not an AIAA paper. In that article the
  $30.5/kg is the Defense Working Capital Fund price of **LH2**, not
  hydrazine. Both the note and the code comment now say so. The $75/kg value
  stands.
- **Electric propulsion recurring cost** (rc-181): $10-15M over 7 kW is
  $1.43-2.14M/kW, so the $1.5M value sits at the bottom of its own class. The
  claim that Psyche and AEPS are cheaper per kilowatt is marked as a
  judgement. (0.12.3 already said the per-string price has no source.)
- **Depot berthing & handover operations, Sample recovery operations**
  (rc-182): both notes say no institutional document prices these on their
  own. They now cite the ceiling, ISS cargo resupply at $191.3M per CRS-1
  mission (NASA OIG IG-18-016).
- **Volatile cargo containment, both rows** (rc-184): "which is what the
  citation covers" pointed at nothing. Both rows are now labelled engineering
  estimates. The note also says NASA's long-term storage work covers cryogenic
  tanks, not a passive water hold.

rc-183 (the economicspace README winner table) belongs to economicspace and is
not applied here.

### 0.12.3 - 2026-10-21

**Data contract 1.23.2 → 1.23.3: sixteen revision candidates make nineteen
cost notes say what their sources hold. No value moved.** Only `notes` cells in
`operational_costs.csv` (18) and `storage_systems.csv` (1), CITATIONS.md and the `pipeline_version`
stamp changed. Each item names its General_Research revision candidate. Every
figure was checked against the source's text, or against the registry's
extracted data where the source is not hosted. Several notes now say plainly
that a figure has no source.

- **Third-party liability insurance** (rc-086): the caps are in 14 CFR
  440.9(c) and (e), not Part 450. The note says they cap the FAA-set MPL amount
  rather than set what every licensee buys.
- **FAA Part 450 licensing, both rows** (rc-087): from 2026 each launch or
  reentry owes a per-launch user fee (51 U.S.C. 50924; 91 FR 21591). It is not
  in these per-programme figures.
- **Launch vehicle reliability** (rc-093): Cross & Vesely 2018 give a new
  vehicle's first-flight failure probability as 0.134, or 0.0898 with
  heritage credit. The 0.90 low end is that heritage-credited case.
- **Mining system first-of-kind success** (rc-094): the Curiosity drill entry
  cites Kinnett et al. 2022; the other entries are marked uncited.
- **Mining system mature success** (rc-095): the fleet record is ~10% of
  almost 400 satellites with a deployment anomaly (Shapiro et al. 1995), a
  per-satellite rate. The "~97-99%" per-deployment figure is now marked as an
  unsourced estimate.
- **Rig salvage fraction** (rc-096): NASA CR-3349's 5-10% (SPS) and 60-90%
  (demonstration satellite) bracket 0.5.
- **Beneficiation energy** (rc-097): "no published figure has been found" is
  no longer true. DOE's 2007 bandwidth study gives 19.3 Wh/kg of ore for
  crushing and grinding. The note says it is terrestrial and per kg of ore,
  against this row's per kg of product.
- **Cost of capital** (rc-098): Damodaran's tables are industry averages
  (7.60%, 8.20%) with no startup premium, so they back the floor. The 10% now
  cites McKeown 2024, and the high end Scottoline & Coleman's 14%+ venture
  debt.
- **Contingency reserve** (rc-099): "industry-standard" had no source. The
  note now cites NASA's record (12 of 13 CADRe missions spent their reserves or
  more; Whitley & Shinn 2012) and the NRC's 23-77% average cost growth.
- **Energy storage usable specific energy, round-trip efficiency, and the
  Li-ion storage row** (rc-100): the 0.80 depth of discharge and the 0.90
  efficiency match Schmitz et al. 2023 Table 3 exactly. Its usable figure,
  175 × 0.80 = 140 Wh/kg, is above this row's 104. **The value is not changed
  here**: 130 Wh/kg has no source, and the notes now say so.
- **Power system specific mass** (rc-101): the ROSA ~150 W/kg and the
  "halving" have no registered source, and the note says so. It cites Lucy's
  184 W/kg (Schmitz 2023), and Hoffman et al. 2000's main-belt array, ~62
  W/kg at 1.5 AU for the array alone. (The registry read that as the system-
  level halving; it is array-level.)
- **Electric thruster + PPU** (rc-102): AEPS is not "similar class". Its
  thruster head is 4.4 kg/kW, so an AEPS string is ~9 kg/kW. The NEXT-C
  thruster mass now reads 12.7 kg, as in the PPU row, instead of 13.5. Neither
  figure has a registered source.
- **Power processing unit** (rc-103): 34.5 kg cites the NEXT-C PPU paper, and
  the note says 7.4 kW is the input and 0.5-7 kW the output.
- **Electric propulsion recurring cost** (rc-104): the $10-15M per string
  has no published source, and the note says so. It cites the Gateway PPE's
  $730.9M fixed price for 60 kW of power generation, with its thrusters bought
  separately.
- **RTG cost** (rc-105): the Space.com fuel arithmetic becomes the Mars 2020
  MMRTG line ($66-70M, IG-17-009) and OIG's notional $223k-263k per mission
  watt (IG-23-010 Table 2), both bracketing $500k/W. The Pu-238 price now cites
  the NIAC report.
- **Autonomous mining control (NRE)** (rc-106): the $2.4B programme is PEBD's
  $2,462.6M. The $150M autonomy stack is marked unsourced.

### 0.12.2 - 2026-10-21

**Data contract 1.23.1 → 1.23.2: nine more propellant notes say what their
sources hold. No value moved.** Only `notes` cells in `propellants.csv`,
CITATIONS.md and the `pipeline_version` stamp changed. Each item names its
General_Research revision candidate, and every figure was checked against the
source's text (Schoenman 1992 against its NTRS abstract, the only text NTRS
distributes).

- **Hydrazine (monoprop)** (rc-111): the Astronautix page becomes JPL TR
  32-1227 (1968): a catalytic-bed reactor measured 235 lbf-s/lbm (~97% of
  theoretical) at 44:1, and 230-235 s at 50:1 was routine. 220 s is the
  conservative end.
- **HTP (98% peroxide)** (rc-112): 165 s had no source. It sits between the
  ~185 s theoretical vacuum Isp and the ~140 s older empirical work observed
  (Hitt et al. 2001).
- **Hydrazine arcjet** (rc-113): 600 s was credited to the MR-510 with no
  source. NASA's arcjet programme (Morren & Curran, TM-105149) put the state of
  the art at ~530 s mission-average at 1.6 kW, set 600 s as its goal, and ran
  300 h at 550 s. The note now calls 600 s the top of the demonstrated range.
- **Nuclear pulse (Orion)** (rc-116): the programme began in 1957, not 1958
  (GA-4891). GA's vehicles were designed for 4,000-6,000 s, and the note now
  gives 10,000 s as the top of Schmidt et al.'s 3,000-10,000 s range.
- **CO / LOX** (rc-117): ~260 s is below the ~300 s NASA gives for CO (Hepp,
  Landis & Kubiak, TM-103728), and the note now calls it conservative. It also
  cites Linne's subscale combustion tests at O/F 0.55.
- **Water (electrothermal / resistojet)** (rc-118): the 150-220 s band and
  the 190 s value had no source, and the note now says they are estimates. The
  one flight measurement, AQUARIUS on EQUULEUS, is 91.7 and 90.3 s at ~6 mN
  and under 14 W, less than half the row's value. **The value is not changed
  here**: re-pinning it is a model change that touches the ISRU search, and is
  left for a release of its own.
- **UDMH / NTO** (rc-157): the Astronautix page becomes the measured NTO/MMH
  engine that brackets it (Schoenman 1992: 309 s at 44:1, 321 s at 286:1). The
  note says no measured UDMH/NTO engine is on record here.
- **Solar thermal (LH2)** (rc-162): "700-900 s demonstrated" had no source.
  The only measured figure is 680 s (Boddy 1980, AFRPL), and 800 s is a design
  figure (811 s for a 2800 K absorber, Woodcock & Byers 2003).
- **Xenon (Hall / ion)** (rc-163): 3,000 s now cites NEXT-C's 1,400-4,160 s
  envelope, and AEPS's ~2,800 s for a Hall thruster.

### 0.12.1 - 2026-10-21

**Data contract 1.23.0 → 1.23.1: five propellant Isp values now cite the
documents they come from. No value moved.** Only `notes` cells in
`propellants.csv`, CITATIONS.md and the `pipeline_version` stamp changed. Each
item names its General_Research revision candidate. Every figure below was
checked against the source's text (Kim 2013 against the registry's extracted
tables, since its full text is not redistributable).

- **hydrolox (LH2 / LOX)** (rc-159): "per RS-25 / RL-10 datasheets" named no
  document. 452 s is the RS-25 table in Jue (NTRS 20020046693): vacuum Isp
  452 s at area ratio 69:1 and O/F 6.0, an exact match. Centaur's RL10A-3-3A
  measured 444.4 +/- 2.5 s at O/F 5.0 (Baumeister, NASA/TM-2015-218736), 1.7%
  lower, and the note now says so. The delivery chains still fly 465 s
  (`delivery.py`), which this release does not touch.
- **methalox (LCH4 / LOX)** (rc-160): "SpaceX Raptor public data" becomes Kim,
  Jung & Kim 2013 (KSPE 17(6)) Table 3, which lists the Raptor upper-stage
  engine at 380 s and 2,940 kN. The note says it is a 2013 development figure,
  and gives the RD-192 methane engine's 356 s from the same paper.
- **kerolox (RP-1 / LOX)** (rc-158): "RocketCEA / Astronautix" becomes a
  measured engine. The RD-191 runs at 337 s (Kim 2013 Table 5), so 340 s is
  0.9% above it. The Saturn V first stage's 304 s (Thapa 2023) is the
  family's low end.
- **Green monoprop (ASCENT / AF-M315E)** (rc-161): the 235 s had no source. It
  is the GPIM GR-1 thruster's predicted vacuum Isp (Spores et al., AIAA JPC
  2014, NTRS 20140012587, Table 1). The "~50% more density-impulse" claim now
  cites the paper's theoretical comparison: 257 s against hydrazine's 235 s
  (+12%), and 1.47 against 1.00 g/cc (+45%).
- **Nuclear thermal (LH2, NTP)** (rc-114): the only source given for 900 s was
  DRACO's target, which no registered document records. The note now cites
  Borowski, McCurdy & Packard (NASA, IEEE Aerospace 2012, NTRS 20120003776):
  "~900 seconds (s) or more", and ~894-940 s from MCNP modelling of the core.

### 0.12.0 - 2026-10-17

**Data contract 1.22.0 → 1.23.0: making hydrolox at an asteroid costs energy
and a plant, and the tables now say how much.** A new column and a new row, and
no existing value moves.

- **`isru_processing_wh_per_kg`** (`propellants.csv`, a new column): the
  electrical energy to turn a propellant's ISRU feed into propellant, per kg
  MADE, on top of liberating the water. **Hydrolox 15,200 Wh/kg**, the low end
  of a 15.2-26.3 kWh/kg band:

  | term | source | per kg at O/F 6 |
  |---|---|---:|
  | electrolysis | DOE HFTO PEM electrolysis targets, system 55 kWh/kg H2 (2022 status) | 7.86 kWh |
  | H2 liquefaction | W. Johnson (NASA GRC), AIAA ASCEND 2023, NTRS 20230014839: 35 kW for 0.3 kg/h through one 20 K cryocooler, up to 3x less with pre-cooling | 5.56-16.7 kWh |
  | O2 liquefaction | same, "< 2 kW" for ~0.96 kg/h | at most 1.79 kWh |

  Cross-check: Kleinhenz & Paz 2021 (NTRS 20210016820), a whole lunar
  water-to-hydrolox plant at 21.3 kWh per kg. The four rows that use their feed
  as it comes (resistojet, water ion, solar-thermal steam, mass driver) state
  **0.0**. ALICE states NaN (its metal half has no source; it is gated out).
  Every other row is NaN because nothing makes it. **A row with an ISRU feed
  and no entry now raises**, as an electric row with no thruster figure does.
- **ISRU propellant plant throughput** (`operational_costs.csv`, a new row):
  **7.28 kg of propellant per year per kg of plant**, band 7.28-13.3. It is
  Kleinhenz & Paz 2021's electrolysis and liquefaction "ridge", 2.6 t for
  11.67 t in 225 days, excavation excluded. It is an upper bound on mass,
  because it includes tanks. The owner chose it over a radiator-only floor.

A column-by-column comparison against 0.11.0 differs only in the new column,
the new row and `pipeline_version`; every other cell of all six tables and the
868-row summary sample is the same text. `operational_costs` has 46 rows, and
the README's bracketed-row count is 66.

⚠️  **The summary hash's recorded platform moves** from Python 3.13 / numpy
2.2.6 / pandas 2.3.3 to **3.14 / 2.5.2 / 3.0.5**, because 3.13 is no longer
installed on the reference machine. The sample's values are identical as text
on the new platform, so nothing but the hash and the stamps moved with it.

### 0.11.0 - 2026-10-15

**Data contract unchanged at 1.22.0: a new destination, `gto`, and no row
moves.** `build_catalog()` writes the same CSVs byte for byte, so
economicspace repins and does not re-run Stage 3. Same shape as 0.3.0: new
code, no new data.

- **`DELIVERY_CHAINS["gto"]`**: a refuelling depot in a standard 28.5 deg GTO
  (200 km perigee, apogee at GEO), where GEO-bound satellites can be topped up
  before their apogee burn. One leg, the existing **LEO -> GTO (perigee burn)**
  row, 2,455 m/s: the first leg of the `geo` chain, so a GTO kilogram is never
  the dearer of the two. No plane change, because the depot sits in the plane
  the launch puts it in.
- **`delivered_cost_usd_per_kg("gto")` = $5,168/kg**, of which $414 is the
  expended tug. Under the cheapest open direct GTO launch, Falcon Heavy
  (expendable) at $6,105/kg, which a new test holds it to.
- **`DOWNLEG_DEPARTURE_DV_M_S["gto"]` = 16 m/s, typed**: lowering perigee
  from 200 km to an entry at ~50 km, taken at apogee. No row exists for it,
  as none does for the LEO deorbit. Downleg cost $24,837/kg.

Every other destination's delivered and downleg price is pinned unchanged by
the tests. The older pinned-price dicts deliberately do not carry `gto`, since
no release before this one priced it.

### 0.10.0 - 2026-10-07

**Data contract 1.21.0 → 1.22.0: krypton's price is a band its two sources
bound, where it was an unsourced point.** General_Research revision candidate
rc-059.

- **Krypton  (Hall)** (`propellants.csv`): **$300 → $794/kg**. The $300 carried
  no source, and the two that exist measure different markets. Idaho National
  Laboratory's 2023 market survey (INL/RPT-23-75203, Sec. 1) found bulk krypton
  hovering around **$1/L**, which at krypton's gas density at standard
  conditions (3.75 g/L) is about $267/kg, so $300 is the bulk end. SETS Space's
  2024 electric-propulsion propellant guide puts flight-grade krypton at
  **$2,100-$4,800/kg**. The band runs from the bulk figure to the bottom of the
  aerospace quote, **$300-$2,100/kg**, by owner decision, and the row carries
  its geometric centre, $794, rounded as every band's centre in this package
  is (`band_centre`). The price is still a component constant rather than a
  column: no propellant row has band columns, and adding them is a schema
  change for one row.

Krypton is now about 13x cheaper than xenon ($10,000/kg) where it was about
33x, and `ref_cost_usd_per_L` moves with it, $165 → $437. Nothing in the
delivery module reads it, so no delivered price moves.

A column-by-column comparison against 0.9.0 differs in that row (price, price
per litre, notes), in the 21 `summary_sample.csv` rows that fly krypton, and
in `pipeline_version`. Nothing else moved.

### 0.9.0 - 2026-10-07

**Data contract 1.20.0 → 1.21.0: the lunar descent is what Apollo flew, and the
ascent has a row of its own.** General_Research revision candidate rc-016.

- **LLO → lunar surface (descent)** (`delta_v_segments.csv`): **1,870 →
  2,050 m/s**. The row cited NASA SP-4029 for 1.87 km/s, and SP-4029's
  lunar-orbit phase tables give the descent engine's velocity change on Apollo
  15, 16 and 17 as 6,813, 6,703 and 6,698 ft/s: 2,077, 2,043 and 2,042 m/s,
  mean 2,054.
- **Lunar surface → LLO (ascent)**, a new row: **1,850 m/s**, the ascent
  engine's velocity change on Apollo 14, 15 and 17 (6,066, 6,059 and 6,076
  ft/s; mean 1,849). The downleg used to take the descent row as a symmetric
  ascent; it now reads this, so a lunar downleg departs on 2,700 m/s where it
  was 2,720.
- **LEO → lunar surface**, the single-stage composite: **5,920 → 6,100 m/s**.

Only `lunar_surface` moves in the delivery module:

| quantity | 0.8.0 | 0.9.0 |
|---|---:|---:|
| `delivered_cost_usd_per_kg("lunar_surface")` | 43,338 | **48,226** (+11.3%) |
| of which stage hardware | 30,597 | 34,737 |
| `delivery_mass_ratio("lunar_surface")` | 4.99 | 5.28 |
| `downleg_cost_usd_per_kg("lunar_surface")` | 44,939 | 44,742 |
| single-stage alternative, kg in LEO per kg landed | 10.96 | 12.81 |

**Every earlier lunar price is still reproducible bit for bit**: the delivery
functions take `burn_dv=` (and the downleg `departure_dv_m_s=`), and
`CHAIN_BURN_DV_BEFORE_V090` / `DOWNLEG_DV_BEFORE_V090` hold what the lunar legs
burned before this release. `tests/test_delivery.py` pins the 0.3.x, 0.4.0-0.7.0
and 0.8.0 lunar prices through them, because every economicspace Stage 2 table
priced before this release has to be re-derivable. Left unset, both arguments
take exactly the old code path.

`delta_v_segments` has 34 rows, where it had 33.

### 0.8.0 - 2026-10-07

**Data contract 1.19.0 → 1.20.0: Falcon Heavy (expendable)'s band now reaches
the price NASA paid for one, and the LEO price anchor moves with it.**
General_Research revision candidate rc-022, settled by the owner's decision
(the same one 0.7.0 took for Pegasus XL) that a launch band may span a
government full-service price as well as a list price.

- **Falcon Heavy (expendable)** (`launch_vehicles.csv`): the band's high end
  was SpaceX's $150M (2017) carried forward by the 2026 Falcon 9 rise, $159M.
  It is now **$178M**, what NASA paid for the Falcon Heavy that launched Europa
  Clipper (NASA OIG IG-24-001, p24; a 2021 award, stated unescalated). The low
  end stays $150M. The centre goes **$154M → $163M**, and $/kg to LEO
  **$2,414 → $2,555**.

**That row is the LEO price anchor**, so every delivered price above LEO moves
with it, and the anchor rule still selects it (the next candidate, Falcon Heavy
with reusable side cores, is $3,333/kg):

| destination | 0.7.0 | 0.8.0 | change |
|---|---:|---:|---:|
| `leo` | 2,414 | 2,555 | +5.8% |
| `geo` | 8,046 | 8,462 | +5.2% |
| `cislunar` | 6,878 | 7,236 | +5.2% |
| `mars_orbit` | 8,706 | 9,154 | +5.1% |
| `lunar_surface` | 42,635 | 43,338 | +1.6% |
| `mars_surface` | 184,811 | 186,306 | +0.8% |

The surfaces move least because most of their price is the stages a chain
expends, which the anchor does not touch. **Every 0.4.0-0.7.0 price is still
reproducible bit for bit** as `delivered_cost_usd_per_kg(dest, 2414.0)`, and
`tests/test_delivery.py` pins that, because every economicspace Stage 2 table
priced in that span has to be re-derivable.

### 0.7.0 - 2026-10-07

**Data contract 1.18.1 → 1.19.0: two launch prices become the bands their
sources give.** Both are General_Research revision candidates, and both rows
are ones no economicspace mission can fly (Electron carries nothing past LEO,
Pegasus XL is retired), so the change reaches this table and nothing priced
from it.

- **Electron** (rc-081, `launch_vehicles.csv`): $7.5M was attributed to Rocket
  Lab's FY2026 Q1 10-Q, which does not contain it. The filing's MD&A gives
  revenue per launch of **$7.1M (Q1 2025) and $9.3M (Q1 2026)**, rising with
  customer mix, and those are now the band; its geometric centre is **$8.13M**,
  $26,226/kg to LEO where it was $24,194.
- **Pegasus XL** (rc-078): the band now runs from the $40M (2017) list price
  carried to 2026 by CPI-U ($54M) up to what NASA's Launch Services Program
  paid for ICON, $56M (2017) at the same factor ($76M; Zapata 2017, p16). Its
  centre is **$64.1M**, $143,722/kg where it was $121,076. A government
  full-service price now bounds a list price by decision: the same choice is
  coming for Falcon Heavy (rc-022), where it moves every in-space price
  downstream and needs its own release.

A column-by-column comparison against 0.6.1 differs in those two rows (price,
band and the $/kg columns derived from them, and their notes), in the 23
`summary_sample.csv` rows that fly them, and in `pipeline_version`. Nothing
else moved, and the LEO price anchor (Falcon Heavy (expendable), $2,414/kg)
did not.

### 0.6.1 - 2026-10-07

**Data contract 1.18.0 → 1.18.1: four notes cells now say what their sources
actually hold. No value moved.** Only `notes` cells, CITATIONS.md and the
`pipeline_version` stamp changed. Each item names its General_Research revision
candidate.

- **Mining reliability growth exponent** (rc-084, `operational_costs.csv`): the
  note credited MIL-HDBK-189 with alpha at 0.3-0.6 for an "active" growth
  programme against 0.1-0.2 for "passive" fielding. MIL-HDBK-189C draws no such
  split. What it gives is Table II (5.2.6.2), historical growth rates by
  system type: 0.27-0.64 for one-shot systems (median 0.47) and 0.23-0.53 for
  time-based ones (median 0.32). The row's 0.30 sits near the bottom of both,
  so it stands; the note now cites Table II, and says the range's 0.10 low end
  is a sensitivity bound below every figure the handbook gives. (The registry
  read "no alpha band anywhere" and proposed dropping the numbers; Table II is
  the band, by a different axis.)
- **Starship (projected)** (rc-082, `launch_vehicles.csv`): the $90M low end
  was cited as a 2026 SpaceX-Voyager contract. Voyager's FY2025 10-K names the
  contract and states no price; the figure is in its final IPO prospectus (Form
  424B4, Jun 2025), Commitments and Contingencies: one Starlab launch at $90.0M
  as of Dec 31 2024 and Mar 31 2025, with $13.5M owed on cancellation. The note
  and CITATIONS.md now cite the prospectus.
- **MMH / NTO (hypergolic)** and **Hydrazine (monoprop)** (rc-083,
  `propellants.csv`): the "DOD FY20" standard prices both rows cite can no
  longer be found to re-check. DLA Energy's FY2025 Aerospace Standard Prices
  (effective Oct 1 2024) are now quoted beside them: MMH $225.40/lb (~$497/kg),
  NTO MON-3 $106.42/lb (~$235/kg), hydrazine $165.75/lb (~$365/kg). They are DoD
  prices including DLA overhead, recorded as the government comparison; the
  values are not re-pinned to them.

### 0.6.0 - 2026-10-06

**Data contract 1.17.3 → 1.18.0: four values re-pinned to their sources.**
Every one is a General_Research revision candidate whose source the registry
read and whose number the row's own method, applied correctly, moves. Each is
named.

- **Atlas V 551** (rc-051, `launch_vehicles.csv`): $153M is ULA's 2016
  RocketBuilder base, and the row is labelled 2026 dollars. Carried by CPI-U
  (Dec 2016 to Aug 2026, x1.3771) it is **$211M**, $11,215/kg to LEO where it
  was $8,132.
- **Minotaur IV** (rc-050): the high end carried ~$50M (2010) forward at x1.45,
  an annual CPI chain that stopped at 2024. CPI-U to Aug 2026 is x1.5155, so
  the high end is **$76M** and the band centre $61.6M where it was $60M.
- **Pegasus XL** (rc-052): $40M (2017), unescalated, becomes **$54M** at CPI-U
  x1.3484, $121,076/kg. The row is `retired`, so nothing searching operational
  vehicles reads it.
- **Deep Space Network time** (rc-030, `operational_costs.csv`): the row
  carried a superseded FY09 MOCS rate ($1,057) forward to $1,530/hr. JPL's DSN
  Services Catalog 820-100 Rev H (Jun 2022) gives the hourly rate base as
  $1,792; at CPI-U to Aug 2026 that is **$2,082/hr** for one 34-m antenna and
  ~$6,245 for a 70-m. The 1,000-4,000 band already held it and stays.

A column-by-column comparison against 0.5.3 differs in those four rows (prices,
the $/kg columns derived from them, and their notes), in 35
`summary_sample.csv` rows that fly Atlas V or Minotaur IV, and in
`pipeline_version`. Nothing else moved. The summary hash was re-recorded on the
reference platform (Windows AMD64, Python 3.13, numpy 2.2.6, pandas 2.3.3).

`validate()`'s flying-fleet launch band rises from $100-$100,000 to
$100-$200,000 per kg to LEO. Pegasus XL at its 2026 price, $121,076/kg, is a
real vehicle at a real price (NASA paid $127,088/kg for ICON in 2017 dollars),
and a band that fires on a true row stops being read. The concept band is
unchanged.

Not taken, and recorded as owner decisions in the registry: raising Falcon
Heavy (expendable)'s band to NASA's $178M Europa Clipper price (rc-022) and
anchoring Pegasus on NASA's ICON price (rc-078) would move a commercial list
price toward a government full-service one, which this table keeps apart
elsewhere (Atlas V's note). The lunar descent row (rc-016) is right to move and
moves every archived lunar price with it, so it waits for a release that
versions the delivery chain.

### 0.5.3 - 2026-10-06

**Data contract 1.17.2 → 1.17.3: four notes cells now say what their sources
actually hold. No value moved.** Only `notes` cells, the CITATIONS table and
the `pipeline_version` stamp changed; every number in every table is the one
0.5.0 shipped. economicspace repins to this tag only to carry the corrected
notes. Each item names its General_Research revision candidate.

- **16 Psyche** (rc-068, `environments.csv`): 2.29e19 kg is the Kretlow (2020)
  SiMDA perturber mass, as Kretlow 2022 (A&A 668:A141) Table 2 lists it, not a
  Siltala & Granvik 2021 figure. Their GM of 1.482 ± 0.052 km3/s2 (2.22e19 kg,
  3% lower) is now quoted beside it, and the ~111 km radius stays attributed to
  them, from the 222 ± 4 km diameter they adopt.
- **65803 Didymos** (rc-067, `environments.csv`): neither 5.28e11 kg nor 390 m
  is in Daly et al. 2023, whose Table 1 gives (5.6 ± 0.5)e11 kg for the binary
  system and a 761 ± 26 m volume-equivalent diameter. Both cells sit inside
  that 1-sigma, so they stay, and the note now says their own source is not
  recorded rather than naming one that does not hold them.
- **1-sol Mars orbit → Earth (TEI)** (rc-070, `delta_v_segments.csv`): 900 m/s
  is now labelled the minimum-energy Hohmann floor. NASA DRA 5.0's
  all-propulsive TEI from the same orbit is 1.563 km/s in all eight 2031-2046
  opportunities (Fig 4-2), because DRA flies a fast return; the floor is kept,
  so a return from this orbit is priced at its cheapest.
- **Mars entry → surface (retroprop)** (rc-072, `delta_v_segments.csv`): DRA
  5.0 Table 4-3 (595 m/s descent plus 15 m/s deorbit for a 110-t lander) is
  now cited as the institutional figure. It sits inside the note's own 0.5-1.0
  km/s band, so 800 stays as the conservative side of it.

The summary hash was re-recorded on the reference platform (Windows AMD64,
Python 3.13, numpy 2.2.6, pandas 2.3.3), which reproduced the 1.17.2 hash
first. A column-by-column comparison of all seven committed files against
0.5.2 differs in `notes` (4 cells) and `pipeline_version` only.

### 0.5.2 - 2026-10-06

**Data contract 1.17.1 → 1.17.2: twenty-one notes cells now say what their
sources actually hold. No value moved.** Only `notes` cells, one code comment
and the `pipeline_version` stamp changed; every number in every table is the
one 0.5.0 shipped. economicspace repins to this tag only to carry the
corrected notes.

All of it comes from the General_Research evidence registry, which read the
cited documents and found the attribution, not the number, wrong. Each item
names its revision candidate.

#### A figure attributed to a document that does not contain it

- **NASA DRA 5.0, four times** (`delta_v_segments.csv`). The 2.65 km/s Mars
  arrival v-infinity on the MOI row (rc-017) and the 2,100 m/s LMO
  trans-Earth injection (rc-073) are two-body derivations this table already
  shows its working for; DRA carries neither, and its only TEI is 1.563 km/s
  from the 1-sol orbit. The 4,100 m/s Mars ascent (rc-074) appears nowhere in
  DRA, which sizes its ascent vehicle by mass and engines, so that row is now
  labelled an unsourced estimate. And the TMI note's "3.6-4.3 km/s" swing
  (rc-071) is DRA's Fig 4-2 read wrongly: 3.545-4.103 km/s over 2028-2046,
  departing a 407-km orbit rather than the row's 200 km. The 3,600 cell is the
  low end and stays.
- **NASA SP-125** (rc-060) is an engine-design handbook with no ascent
  delta-v in it; the 9,400 m/s surface-to-LEO note now cites Curtis alone.
- **arXiv:1406.5027** (rc-015) is a 13-object targeted survey with no
  population statistic, so "median NEA Δv" pointed at nothing. The 6,500 m/s
  row now cites the 6.65 km/s **peak** of the Benner compilation in Elvis et
  al. 2011, and says the population median runs higher (8.88 km/s, ssoBFT).
- **ITU-R S.1003** (rc-079) is a disposal-orbit recommendation that never
  says "eclipse". The GEO row's 72-minute maximum now cites ECSS-E-HB-31-01
  Part 15A, and the ~45-day season is stated as geometry.
- **NASA ISS Facts and Figures** (rc-069) says ~90 minutes and 16 sunrises a
  day, not 92.7 min and ~36 min of shadow. Those are now attributed to orbital
  mechanics for a 400-km circular orbit, which is what the cells encode.
- **The ESA Ariane 6 overview** (rc-080) states payloads and no price. Both
  Ariane 6 rows now say their prices are estimates with no institutional
  source, since Arianespace publishes no list price.

#### A note whose own fact was off

- **Launch insurance** (rc-031): the 2023 rate reset followed the Viasat-3
  and Inmarsat 6-F2 losses, not Intelsat 33e (Plane Talking Q4-2023).
- **RTG specific power** (rc-041, rc-043): the MMRTG is 110 We at **44** kg,
  2.5 W/kg (NASA OIG IG-23-010 Table 1), in both `operational_costs.csv` and
  `storage_systems.csv`; and 1.5 kg/yr of Pu-238 is DOE's **goal** for 2026,
  where actual output 2018-2021 was 0.77 kg against 1.5 kg planned. The
  row's allocation-not-cost argument gets stronger.
- **Electric propulsion efficiency** (rc-040): Hall thrusters run ~0.51-0.69,
  the AEPS ETU-2 measurement across its throttle range. The 0.60 value and its
  0.45-0.72 band already contain it.
- **Mission operations** (rc-047): OSIRIS-REx operations obligated $210.0M
  over FY2017-FY2023 ($30.0M/yr) per the Planetary Society budget dataset;
  the $283M over 9 years the row was set from was the pre-return plan. 31.4 is
  within 5% of the prime-mission rate and stays.
- **Nuclear thermal** (rc-042): NERVA reactor tests through early 1968
  demonstrated ~800 s; 825 s was the engine rating, and the XE engine tests had
  not yet run.
- **ALICE** (rc-044): 210 s is near the ideal value; static motors delivered
  56-133 s, 27-64% of ideal. The row is gated out of runs either way.
- **Aerobraked LEO return** (rc-053): Mars Global Surveyor flew it first, and
  "~6 months" matched no campaign (Odyssey ~2.5, MRO ~5, MGS ~10).
- **`MARS_LANDED_MASS_FRACTION`'s comment** (rc-039): on JPL's
  best-estimated entry masses, MSL is 28.5% and Perseverance 30.5%, not 27.6%
  and 29.8%. The constant, 0.30, is unaffected; README and CITATIONS.md quote
  the new pair.

#### A citation that named no document

- **Space Shuttle** (rc-021): "Pielke & Byerly" now names its venue, Nature
  472:38 (2011), with NASA OIG IG-24-001's ~$1.45B a launch as a cross-check.
- **Drilling / excavation energy** (rc-026): "Zacny et al." now names
  Metzger, Zacny & Morrison 2020 and Zeng et al. 2007.
- **In-space propellant transfer loss** (rc-028): the 1% low end now cites a
  ground LH2 transfer study, flagged as a preprint that assumes space-rated
  pumps.

The summary hash was re-recorded on the reference platform (Windows AMD64,
Python 3.13, numpy 2.2.6, pandas 2.3.3, AVX512 off), which reproduced the
1.17.1 hash first. A column-by-column comparison of all seven committed files
against 0.5.1 differs in `notes` (21 cells) and `pipeline_version` only.

### 0.5.1 - 2026-10-04

**Data contract 1.17.0 → 1.17.1: two citations that could not back their
numbers are withdrawn, and the numbers are now labelled unsourced. No value
moved.** Only three `notes` cells and the `pipeline_version` stamp changed;
every number in every table is the one 0.5.0 shipped. economicspace repins to
this tag only to carry the corrected notes.

#### Two rows cited sources that do not hold their numbers

Both were found by the General_Research evidence registry (its revision
candidates rc-048 and rc-061).

- **`Beneficiation / on-site processing energy`** (`operational_costs.csv`,
  500 Wh/kg of refined product, range 100-2,000) cited "NASA
  Money-Mass-ematics 2023". The only NASA document of that name is a 4-page
  classroom worksheet for grades 7-8 about laser communications, and it never
  mentions beneficiation, ISRU or processing energy. The row now says it is an
  unsourced engineering estimate. No published per-kg beneficiation energy
  figure has been found to replace it.
- **`HTP-98`** (component price ~$5/kg, which feeds the `HTP` and
  `HTP / RP-1` rows of `propellants.csv`) cited "Evonik / Peroxide Propulsion
  propellant-grade quotes 2024" on peroxidepropulsion.com. That domain now
  serves unrelated content and the quote is gone. Three NASA peroxide-program
  reports were read in its place and none carries a price. The component
  comment and both rows' notes now say the price is unsourced and awaits
  re-sourcing.

⚠️  **Unsourced is not the same as wrong.** Both values stay because nothing
better has been found, not because anything confirmed them. Treat them as
judgement, the same as the other rows whose notes say so.

The summary hash was re-recorded on the reference platform (Windows AMD64,
Python 3.13, numpy 2.2.6, pandas 2.3.3, AVX512 off). That environment
reproduced the 1.17.0 hash before the change, and the new hash differs only
because of the `pipeline_version` column.

**Also in this release, tests only:** `REEXPORTED_ON_CONSUMER_MAIN` is retired from
`tests/test_consumer_contract.py`. It held ten names economicspace's Stage 3
adapter re-exported at import and nothing read, kept "until v1.36.0 merges
there". It has, and economicspace's main (master v1.37.0) references none of
the ten anywhere. `CONSUMER_SURFACE` was re-checked against that main by the
same grep and matches it name for name. The 0.5.0 entry below still describes
the tuple as it shipped.

### 0.5.0 - 2026-09-29

**Data contract 1.16.0 → 1.17.0: every fairing volume is now derived from a
cited drawing, or left blank with a reason, and values moved.** A consumer
reading `fairing_volume_m3` should take the release that carries this and
re-run. economicspace repins to this tag. The tests, CI, docs and
build-floor changes below it moved no name, table or number.

#### Fairing volumes are read off a drawing, or left blank

Until now, 37 of the 76 launch rows had no `fairing_volume_m3`, and the other
39 typed one with no source. A consumer that filled the blanks with a default
was pricing those rows on a number nobody had chosen. economicspace's Stage 4
used 100 m³, and SLS Block 1 won 332 rows of a cislunar sample on it. The
column is the **usable** payload envelope, and the new `spacecost/fairings.py`
derives it at import. A row that types it raises.

- **`guide`**: the envelope a user's guide draws with its dimensions printed,
  revolved about the axis. Arcs with a printed radius are followed, cones take
  their top diameter from a printed half-angle, and an unprinted top closes to
  a point.
- **`published`**: the maker states the usable volume (LVM3, Gravity-1,
  Saturn V).
- **`estimate`**: only the outer diameter and length are published. The
  volume is that cylinder times `FAIRING_FILL_RATIO`, the median envelope fill
  of the guide rows that print both (0.482, range 0.27-0.63). It is derived,
  never typed.
- **`none`**: NaN, with the reason in `notes`. Most Chinese commercial
  vehicles publish a diameter only.

The method reproduces the two totals a guide prints, and import asserts both:
New Glenn's 458 m³ and SLS Block 1B's 621 m³. New column `fairing_basis`, and
every launch row's `notes` gains a closing `Fairing volume:` sentence naming the
document and figure. Sources are in [CITATIONS.md](CITATIONS.md).

Every row whose volume moved:

| row | status | was | now | basis |
|---|---|---:|---:|---|
| Falcon 9 (reusable) | operational | 145 | 157 | `guide` |
| Falcon 9 (expendable) | operational | 145 | 157 | `guide` |
| Falcon Heavy (reusable side cores) | operational | 145 | 157 | `guide` |
| Falcon Heavy (expendable) | operational | 145 | 157 | `guide` |
| SLS Block 1 | operational | blank | 216 | `guide` |
| Atlas V 551 | operational | 233 | 127 | `guide` |
| Vulcan Centaur VC2 | operational | 233 | 171 | `guide` |
| Vulcan Centaur VC4 | operational | 233 | 171 | `guide` |
| Vulcan Centaur VC6 | operational | 233 | 171 | `guide` |
| New Glenn | operational | 480 | 458 | `guide` |
| Electron | operational | 1.85 | 1.19 | `guide` |
| Alpha | operational | 22 | 12 | `guide` |
| Minotaur IV | operational | blank | 13.4 | `guide` |
| Soyuz-2.1a | operational | 80 | 75.1 | `guide` |
| Soyuz-2.1b | operational | 80 | 75.1 | `guide` |
| Angara A5 | operational | blank | 127 | `estimate` |
| Proton-M | operational | blank | 91.1 | `guide` |
| Ariane 6 (A62) | operational | 124 | 140 | `guide` |
| Ariane 6 (A64) | operational | 124 | 245 | `guide` |
| Vega C | operational | 47 | 38.8 | `guide` |
| H3 (24L) | operational | 184 | 168 | `estimate` |
| H3 (30) | operational | blank | 107 | `estimate` |
| PSLV-XL | operational | 34 | blank | `none` |
| Long March 2C | operational | blank | 35.7 | `guide` |
| Long March 2D | operational | blank | 29.7 | `estimate` |
| Long March 3B/E | operational | blank | 63.7 | `guide` |
| Long March 5 | operational | 157 | 126 | `estimate` |
| Long March 7 | operational | 111 | blank | `none` |
| Long March 10B | operational | blank | 128 | `estimate` |
| Ceres-1 | operational | blank | 3.41 | `guide` |
| Gravity-1 | operational | blank | 100 | `published` |
| Zhuque-3 | operational | 190 | blank | `none` |
| Pallas-1 | operational | blank | 75.4 | `guide` |
| Delta IV Heavy | retired | 310 | 216 | `guide` |
| H-IIA 204 | retired | 122 | 82.5 | `guide` |
| Pegasus XL | retired | blank | 2.04 | `guide` |
| Ariane 5 ECA | retired | blank | 209 | `guide` |
| Vega | retired | blank | 20 | `guide` |
| Saturn V | retired | blank | 91.5 | `published` |
| Starship (projected) | development | 1000 | 684 | `guide` |
| Neutron | development | 113 | 183 | `guide` |
| Terran R | development | 340 | blank | `none` |
| Nova | development | 80 | blank | `none` |
| Eclipse (MLV) | development | 160 | blank | `none` |
| Tianlong-3 | development | 150 | blank | `none` |
| Long March 10 | development | 310 | blank | `none` |
| Long March 9 | development | 1000 | blank | `none` |
| SLS Block 1B (Cargo) | concept | 340 | 621 | `guide` |
| SpinLaunch Orbital | concept | 0.6 | blank | `none` |
| Light-gas gun (orbital) | concept | 0.05 | blank | `none` |
| StarTram (maglev) | concept | 200 | blank | `none` |
| Skylon / SABRE | concept | 140 | 212 | `guide` |
| Sea Dragon | concept | 6000 | blank | `none` |

⚠️  **The largest moves are rows that were typed without a source.** Delta
IV Heavy's 310 m³ and Starship's 1,000 m³ read as outer volumes; the drawn
envelopes are 216 and 684. Atlas V 551 is quoted with the 5-m Short fairing,
not the 5-m Long that 233 m³ implies. SLS Block 1 takes the 5-m Delta IV
fairing NASA documents for a Block 1 cargo flight (ESD 30000 s6.2.1). That
configuration has never flown, and the row's note says so.

⚠️  **Rows that had a typed volume and now read blank** (PSLV-XL, Long March
7, Zhuque-3 and several development and concept rows) had no source for it. A
consumer that defaults a blank now defaults these too.


#### The consumer contract follows what economicspace reads

`tests/test_consumer_contract.py` now lists what economicspace actually
reads, found by grepping it for `spacecost.<name>` on its main (master
v1.35.0) and on its pending master v1.36.0. It had mirrored that repo's Stage
3 adapter, which re-exports most of `__all__`, and so had missed what Stage 2
reads directly:

- **added**: `LEO_LAUNCH_VEHICLE`, `delivery_mass_ratio` and
  `delivery_hardware_usd_per_kg`, which Stage 2 reads, and
  `ENVIRONMENTS_REFERENCE`, which the Stage 3 adapter re-exports and its
  banner counts.
- **new**, `SUBMODULE_SURFACE`: four names reached through a submodule, which
  `__all__` does not cover (`delivery`'s three hardware rates, read by the
  worked calculation, and `prices.merge_propellant_prices`, read by
  `verify_stage3.py`).
- **new**, `REEXPORTED_ON_CONSUMER_MAIN`: ten names the adapter on
  economicspace's main re-exports at import and nothing there reads:
  `LITRES_PER_GAL`, `LITRES_PER_BBL`, `COMMODITY_DENSITY_KG_PER_L`,
  `load_storage`, `load_environments`, `propellant_mass_for_dv`,
  `cost_per_dv_usd_per_kg`, `build_transportation_summary`,
  `cheapest_launch_to` and `mission_cost_breakdown`.

⚠️  **The first draft of this change dropped nine of those ten**, because
master v1.36.0 stops re-exporting them. v1.36.0 is on an unmerged branch.
economicspace's main still assigns every one at import, so a contract taken
from the branch would have let this package delete a name the released
consumer cannot import without. They stay until v1.36.0 merges there. The
tenth, `load_environments`, had never been listed.

**CI now asks the contract of the built wheel**, from outside the tree, as
well as of the source. The wheel step walked `__all__` alone, so it could see
neither a name deleted together with its `__all__` entry nor anything reached
through a submodule. Checked both ways: the step passes with the tree broken
and the wheel intact, and fails naming `spacecost.delivery.STAGE_HARDWARE_USD_PER_KG`
when that one name is removed from the installed wheel.

#### An audit of the prose against the code

Four README passages still described an earlier release, each beside a
correct one:

- **The delivery example printed `26813.64` for `lunar_surface`.** The model
  has said **42,635** since v0.4.0, and the table two screens further down
  says so. `tests/test_docs.py` now runs every Python block in the README, as
  a doctest with ELLIPSIS where it shows `>>>`, so the example is held to the
  code rather than to memory. It stops its digits short because every figure
  in it is an `exp()`.
- **"The launch price ... at the low end of its band."** Since v0.4.0 the
  delivery chains read the headline, the band's centre, and the section below
  that table says so. Now it says centre.
- **"The downleg departure delta-v: typed."** That was v0.3.0. Since v0.3.1
  four of the six are `DELTA_V_REFERENCE` lookups. Three figures are still
  typed: the LEO deorbit, the GEO deorbit and the lunar TEI component.
- **"All 64 bracketed rows".** v0.4.0's `Expendable upper stage recurring
  cost` made it 65. A test now holds the figure to the tables.

Smaller: LH2 carries about **twenty** times kerolox's tank per kilogram
burnt, not fourteen. Fourteen is the volume ratio, before the deep-cryogen
tank multiplier. The package docstring promised all seven CSVs "byte for
byte", which the README declined to promise for the summary; it now states
both contracts. And it and the README now say Stage 2 reads this package too.

#### The strictest test had never run in CI

`test_summary_hash_on_the_reference_platform` holds the summary's BYTES, and
it skips on any host that is not the recorded platform: Windows, AMD64,
**Python 3.13, numpy 2.2.6, pandas 2.3.3**. The matrix runs 3.9, 3.12 and
3.14 on the newest numpy and pandas, so no leg ever matched. The test was
skipped on every run, which is the rot the README's "Changing a row" warns
about, reached a different way: not a stale block, but a matrix that moved
around a correct one.

A new CI job, `reference-platform`, reads that block out of
`summary_meta.json`, installs exactly those versions, and runs
`tests/test_parity.py` with `SPACECOST_REQUIRE_REFERENCE_PLATFORM=1`, under
which a platform mismatch FAILS instead of skipping. Because the job reads the
block, re-recording the platform moves the job with it. Its first run passed
the hash test outright: 17 passed, none skipped.

⚠️  **The block pins versions, not the CPU**, and numpy picks its float64
`exp()` kernel by CPU at run time; an AVX512 host takes numpy's own AVX512F
implementation. The platform was recorded on an AVX2-only machine and the
first run drew an AVX2-only runner. Hosted runners vary, so the job sets
`NPY_DISABLE_CPU_FEATURES` to switch AVX512 off, and prints numpy's dispatch
so a mismatch can be read from the log.

Nothing in `reference/` moved. The recorded hash still reproduces off the
reference platform too: Windows, Python 3.14, numpy 2.5.2 and pandas 3.0.5 on
an AVX2 machine give the same bytes.

#### The build floor, and two things CI would have tripped on

- **`setuptools>=68` could not build this package.** The PEP 639
  `license = "MIT"` string needs 77: 76.1.0 rejects `pyproject.toml` and 77.0.3
  builds it, both tried. The floor is 77 now. pip's isolated build always
  fetched a newer one, which is why it never showed.
- **The Python 3.9 leg moves to `ubuntu-24.04`.** `ubuntu-latest` becomes
  26.04 from 2026-10-19, and there is no 3.9 build for it, so that leg would
  have gone red with nothing here changed. The other Linux legs still track
  `latest`.
- **`actions/checkout` v5 and `actions/setup-python` v6**, the first majors on
  Node 24. Every run was carrying a warning that the v4 / v5 pair was being
  forced off the deprecated Node 20.

#### `spacecost launch` prints the whole band

It printed the headline and the LOW end of its range, which since v0.4.0 is
half a band around a centre, and all three payload columns whichever
destination was asked about. It now prints the destination's payload, then
`_low`, headline and `_high`, and `price_basis`, which is what says whether a
price is the launcher's own or somebody's estimate. New Glenn, cheapest on the
open market at $1,922/kg, reads `reported` there, and that is the whole reason
the delivery chains do not anchor on it. Output only; the ranking is
unchanged.

`cheapest_launch_to` with an unknown destination still raises `KeyError`, as
it did, but the message names the three it accepts instead of echoing the bad
key back.

### 0.4.0 - 2026-09-23

**The launch table, re-audited and more than doubled: 36 rows to 76, every
figure given a stated range with the headline at its centre, and a new
delivered-price model built on it.** Data contract **1.15.0 → 1.16.0**, and
VALUES moved, so this is the direction of the rule that obliges the bump.
`operational_costs` gains one row (below). The other four tables are
value-for-value identical apart from their `catalog_date` and
`pipeline_version` stamps.

🚨  **This release re-prices economicspace in BOTH Stage 2 and Stage 3.**
Stage 2: every in-space price comes from `delivered_cost_usd_per_kg`, and that
model changed (next section). Stage 3: the launch CSV, the cross-join summary
(39,852 → 84,132 rows) and every $/kg a Module 4 ranking reads have moved. The
20-cell campaign and its frozen `campaign/stage2/` prices were measured under
0.3.x, so nothing measured there compares across this release until it is
re-run. `delivered_cost_usd_per_kg(dest, 4253.0, stage_hardware=False)`
reproduces every 0.3.x delivered price bit for bit, which is what re-deriving
an old result needs. `downleg_cost_usd_per_kg` did not move.

#### Delivered prices: a new model, chosen for today's market

`delivered_cost_usd_per_kg` is the launch cost a kilogram already in space
avoids, and it is the miner's REVENUE. Two things were wrong with it. Both are
fixed against **today's** market, reading the same central figures as the
rest of the package: each launch row's headline and each cost row's `value`.

- **The LEO price was Falcon 9 (reusable) at $4,253/kg, chosen as "the
  cheapest operational figure", which it never was.** It is now whatever a
  stated rule selects: operational, `open`, priced by the launcher itself
  (`published` or `contract`), lowest headline `usd_per_kg_to_leo`. That is
  **Falcon Heavy (expendable), $2,414/kg**, SpaceX's $150-159M for 63.8 t. New
  Glenn's $1,922 is excluded because the bottom of its range is a rival's
  estimate; Starship because it does not fly. The rule is asserted at import, so a table edit
  that changes the winner fails loudly instead of re-pricing every
  destination. New exports: `LEO_LAUNCH_VEHICLE`, `leo_anchor_candidates()`.
- **Every stage a chain expends was charged for its launch and never for
  being built.** `delivery_hardware_usd_per_kg()` now charges tug dry mass at
  the new `Expendable upper stage recurring cost` row, lander dry mass at
  `Surface lander recurring cost`, what an entry discards at the TPS rate, and
  the propellant at the hydrolox price, each at its row's `value`.

| destination | 0.3.x | 0.4.0 | of which hardware |
|---|---:|---:|---:|
| `leo` | 4,253 | 2,414 | 0 |
| `geo` | 12,526 | 8,046 | 937 |
| `cislunar` | 10,810 | 6,878 | 742 |
| `mars_orbit` | 13,496 | 8,706 | 1,046 |
| `lunar_surface` | 21,210 | 42,635 | 30,597 |
| `mars_surface` | 45,105 | 184,811 | 159,209 |

Orbital destinations fall about a third; the two surfaces rise steeply,
because a lander ($200k/kg) and an aeroshell ($50k/kg) were being thrown away
for free. Two new tests hold the result
against the market: GEO may not exceed buying GTO directly and flying only the
apogee burn, and cislunar may not exceed the cheapest direct escape launch.
`delivered_cost_usd_per_kg` gains `stage_hardware=True`; with it `False` the
function is linear in `leo_usd_per_kg` again, as before.

⚠️  **Still a lower bound, and meant to be.** No NRE, no programme overhead,
and a hydrolox tug nobody sells as a product yet. Lunar surface at $42,635/kg
sits against real CLPS delivery at roughly $1M/kg.

New `operational_costs` row **`Expendable upper stage recurring cost`**,
$4,800/kg of stage dry mass: the geometric centre of a range from $1,750
(Falcon 9's mass-produced kerolox stage, $7-10M on ~4 t) to $13,400 (Centaur
III, the hydrolox stage the chains actually fly, built at a low rate).

**Falcon Heavy (reusable)'s optimistic 57 t LEO is removed.** It had no
source, and a headline centred on an unsourced end would carry the error into
every figure derived from it. Its band collapses onto 30 t.

#### Errors fixed in existing rows

These were wrong rather than stale. Each row's `notes` now says what it used
to carry.

- **SLS Block 1B** was `operational`; it never flew, and NASA cancelled it
  with the Exploration Upper Stage in Feb 2026. Now `concept`. Its $4.1B
  was NASA OIG's per-Artemis-flight figure *including Orion*; it now carries
  the launch-only $2.5-2.8B. Its 41 t GTO had been scaled, not published, and
  is gone. **SLS Block 1**, which has flown twice, is added.
- **Zhuque-3** carried 21 t / 18.3 t LEO, which are the figures for the
  enlarged ZQ-3E. The ZQ-3 that flies lifts 8 t reusable (11.8 t expendable).
  Promoted to `operational` after two successful orbital flights.
- **Terran R** paired its 33.5 t *expendable* LEO with a reusable price; now
  23.5 t. **Nova** carried 5 t as fully reusable; the figure is 3 t.
- **Vulcan VC6** was priced at $110M, which is ULA's *starting* price for the
  smallest configuration. Its 7,200 kg "escape" was the GEO payload. And it
  has never flown (every Vulcan to date was VC2S or VC4S), so it drops from
  TRL 9 to 8 while staying `operational` as a configuration of a flying
  vehicle.
- **PSLV-XL** carried 1,100 kg to escape. Chandrayaan-1 and the Mars Orbiter
  Mission were both put into Earth orbit and raised themselves; now 0.
- **H3 (24L)** cited the ¥5B target, which is for the H3-30.
- **Soyuz-2.1b** GTO was the Kourou figure; Soyuz has not flown from Kourou
  since 2022.
- **Atlas V** is still `operational` but ULA stopped selling it in 2021; it is
  now marked `sold_out`.
- Prose: LVM3 was called human-rated (Gaganyaan has not flown crew); H-IIA was
  "49 flights" (50); New Glenn's "3 successful flights" omitted that NG-3 left
  its payload in the wrong orbit.

#### Every figure is a range, and the headline is its centre

Where a source gave a range, the row used whichever end was to hand, which for
New Glenn was the LOW price. Every row now states either one figure, where the
source gives one, or the low and high ends of a credible range, and a ranged
headline price and payload are DERIVED as the range's geometric centre,
`sqrt(low x high)` to three significant figures (`vehicles.band_centre`). A
narrow range barely moves; a wide one lands in the middle rather than at an
end. Geometric rather than arithmetic, because launch prices are uncertain by
factors: the Shuttle's $450M-$2.1B centres at $972M, not $1.28B.

The ranges themselves lean conservative, and that is where the conservatism
now lives: a target (anything not yet flying) is always the optimistic end,
never the headline. The largest LEO moves: Zhuque-3 $1,429 → $4,425/kg,
Starship $900 → $1,603 (a 35-100 t range, from what Block 2 delivered to the V3
target), Falcon Heavy reusable $1,702 → $3,333 (30 t, since SpaceX publishes no
LEO figure for that mode), Vega C $11,212 → $16,581, New Glenn $1,511 → $1,922.
Starship's `tanker_flights_for_escape` stays at 12, the centre of the 8-16
quoted. The full value-by-value list is recoverable with a `git diff` of
`reference/launch_vehicles.csv`.

#### 40 new rows

Configurations people actually price: Falcon 9 and Falcon Heavy expendable,
Vulcan VC2 and VC4, H3-30. Flying vehicles that were missing: SLS Block 1,
Minotaur IV, Soyuz-2.1a, Angara A5, Proton-M, Spectrum, GSLV Mk II, SSLV, Nuri,
Long March 2C, 2D, 3B/E, 4C, 6A, 8A, 10B and 12, Kuaizhou-1A and -11, Ceres-1,
Gravity-1, Kinetica-1 and -2, Jielong-3, Zhuque-2E, Pallas-1. In development:
New Glenn 9x4, Soyuz-5, Epsilon S, Hyperbola-3. Retired, for the historical
figures a reader will meet: Pegasus XL, Ariane 5 ECA, Vega, Space Shuttle,
Saturn V.

**Deliberately not added**, for want of a price or payload worth citing:
Angara-1.2, Antares 330, Long March 11, 12A and 12B, Hyperbola-1, Ceres-2,
RFA One, Astra Rocket 4, and the Iranian and North Korean launchers, which are
not a market.

#### Schema: 20 new columns on `launch_vehicles.csv`

Appended after the existing 18, so no existing column moved position.

- `country`, `availability` (`open` / `restricted` / `government_only` /
  `sold_out` / `unavailable`), `reusability`, `core_propellant`,
  `first_flight_year`, `price_basis`.
- `list_price_usd_low` / `_high` and `payload_{leo,gto,escape}_kg_low` /
  `_high`.
- `usd_per_kg_to_{leo,gto,escape}_low` / `_high`, derived.

⚠️  **`usd_per_kg_to_*` is now DERIVED at import, not typed.** A row that
types one raises. So does a headline outside its own band, a vocabulary typo,
an unknown key, or a row that does not state `availability`.

⚠️  **`payload_gto_kg` and `payload_escape_kg` are now float columns.** A
payload of NaN means "no figure published", which is not the same as 0, "does
not go there", and a column holding NaN cannot be int64. The CSV writes
`5500.0` where it wrote `5500`. `first_flight_year` is nullable `Int64`, so it
writes `2010`, or nothing for a vehicle that has not flown.

#### API

- `cheapest_launch_to(..., purchasable_only=False)` and `spacecost launch
  --open-only`: keep only `availability == "open"`. Off by default.
- `validate` holds the launch price and payload bands to the same
  inside-its-own-range rule as `operational_costs`.
- `tests/test_delivery.py` pinned `DATA_VERSION == "1.15.0"` as a stand-in for
  "delivery is not an output". It now checks that directly.

### 0.3.2 - 2026-09-22

**A test fix, and it is a fix to the CONTRACT rather than to a number.** No
package code changed, no value moved, the data contract stays 1.15.0.

#### 🚨 0.3.1's tests claimed a cross-platform guarantee this package declines to make

`tests/test_delivery.py` asserted `==` on every platform. CI went red on the
first push, on `lunar_surface` and nothing else: Linux returns
`21209.958393766807` where Windows returns `21209.9583937668`. One ULP.

That was not a defect in `delivery.py`. It was the wrong contract, and this
package already had the right one written down. [The output is a
contract](README.md#the-output-is-a-contract) says the six reference tables
are byte identical on every platform BECAUSE they pass values through, and the
composite summary is promised only "the same values, to a few ULP" BECAUSE it
runs through `exp()` -- the platform libm, which IEEE 754 does not require to
be correctly rounded. **Every number in `delivery.py` is a mass ratio, so
every number in it is `exp()`.** The tests were written to the consumer's
bit-identity standard and imported it into a package that says, in its own
README, that it cannot promise that here.

⚠️  **`lunar_surface` failing ALONE is the tell.** It is the only chain with
two burns at different dry-mass fractions, so it compounds the most rounding;
the single-burn chains happened to land on the same float. A cross-platform
claim that holds for six of seven cases is a claim that has not been tested.

✅  **Fixed with `test_parity.py`'s own pattern rather than a new one**: exact
on the platform `reference/summary_meta.json` was recorded on, and a 1e-12
relative tolerance elsewhere. Not a relaxation -- on the recording platform it
is the same exact comparison, and the tolerance only applies where an exact
one would assert something `exp()` cannot deliver.

⚠️  **The tolerance was chosen against the smallest REAL change this module
could suffer, not by eye.** Deriving `TUG_ISP_S` is the smallest at **2.96%**;
1e-12 sits nine orders of magnitude below that and four above the observed
libm spread. Proved by feeding the checker the actual value CI returned (it
passes), the value the Isp swap would give (it fails), a 1e-9 drift (fails)
and a 1e-15 one (passes) -- and by confirming the exact comparison still bites
on the reference platform.

⚠️  **economicspace is unaffected and does not have to move for this.** It
runs on the reference platform, its own bit-identity is unchanged and
independently verified, and it does not run this package's test suite. The
repin to 0.3.2 is so the tag it pins has a green suite, not because anything
it computes changed.

### 0.3.1 - 2026-09-21

Data contract unchanged at **1.15.0**, no value moved, every `delivery` output
bit-identical to 0.3.0. An audit of what the module DERIVES against what it
merely states.

#### Four more lookups

The downleg departure burns were all typed at 0.3.0 on the argument that two
of six had no row. Four of them do, so four of them are lookups now:
`cislunar` off `TLI -> NRHO insertion`, `mars_orbit` off `1-sol Mars orbit ->
Earth (TEI)`, `mars_surface` off the ascent-plus-TEI pair, and the 1,870 m/s
ascent component of `lunar_surface` off the descent row it is symmetric with.

**Deriving what agrees and typing what does not is right; typing all six
because two could not be derived was not.** That is the sharper version of the
0.3.0 note, and the correction is worth having: a blanket exception is how a
register stops being a decision.

#### 🚨 `TUG_ISP_S` is 465 s and this package's hydrolox row says 452

The chains fly a **465 s** cryogenic upper stage. `PROPELLANTS_REFERENCE`
carries hydrolox at **452 s**, the RS-25 / RL-10 datasheet figure. 465 is the
top of the 450-465 s band an upper STAGE is quoted over, which is the right
figure for a tug and is what the consumer's published in-space prices were
computed with.

⚠️  **Deriving it is a model change, not a refactor.** Measured: swapping 465
for 452 moves the delivered price **+2.96% cislunar, +3.29% geo, +3.63%
mars_orbit, +3.65% mars_surface, +5.21% lunar_surface**. Those are published
downstream. Left as it is; **the discrepancy is asserted at import instead**,
so the row cannot move under the comment that describes it.

The same treatment is now applied to the GEO deorbit burn, which is 1,490 m/s
against a row of 1,488: typed, and pinned to the row it disagrees with.

#### A register, because a derivation claim decays one literal at a time

`tests/test_delivery.py` reads the module's **source** and requires every
numeric literal to be either algebra (`0` and `1`) or a row on `TYPED` saying
which table cannot supply it. No test of the outputs can catch this: a
hardcoded 3,600 and a looked-up 3,600 give identical numbers and identical
hashes right up until the row moves and only one follows.

⚠️  **Both halves are findings.** A literal with no row is a value that
stopped being derived; a row with no literal is a permission still granted for
a number that has gone. Proved by planting one of each, and by planting a
literal that changes no value at all -- the case the import assertions cannot
reach.

### 0.3.0 - 2026-09-21

Data contract `pipeline_version` **unchanged at 1.15.0**, and that is the
headline rather than a footnote: `build_catalog()` writes the same seven CSVs
byte for byte, `reference/` needed no regeneration, and **economicspace does
not have to re-run Stage 3 for this.** A repin is enough. The rule is
one-directional and this release is the other direction: new code, no new data.

#### A seventh module: `delivery`, the staged leg chains

Moved out of economicspace's `modules/mineral_value.py` (Stage 2), where it had
lived since that module's v1.2.0. It answers two questions:

- `delivered_cost_usd_per_kg(dest)` — the launch cost a kilogram already in
  space avoids, walked backwards through a chain of real stages.
- `downleg_cost_usd_per_kg(dest)` — capsule, TPS, a share of the recovery
  campaign, and the departure burn that has to carry all three.

plus `delivery_mass_ratio` and `stage_mass_ratio`, and the constants behind
them: `DELIVERY_CHAINS`, `DOWNLEG_DEPARTURE_DV_M_S`, `LEO_LAUNCH_USD_PER_KG`,
`MARS_LANDED_MASS_FRACTION`.

**Why here.** The block it came from opened by admitting what it was: *"Constants
below are cross-referenced to Module 3. They are duplicated rather than
imported because Module 2 runs BEFORE Module 3 in the pipeline order … If you
change one of these, change it in Module 3 too."* Nine numbers retyped by hand
under a manual-sync instruction. That justification was concatenation order,
and it stopped applying the moment Stage 3 became this package: a pip-installed
package has no position in a pipeline. Nothing in the block knows what an
asteroid is.

**Every chain delta-v is now a lookup, not a literal.** `DELTA_V_REFERENCE` is
the single authority for all nine, and `tests/test_delivery.py` fails if a
literal creeps back in.

⚠️  **The downleg delta-v are typed, and that is deliberate.** Four of six
agree with a row exactly; a LEO deorbit burn has no row at all, and the GEO
figure disagrees with `GEO -> Earth (deorbit to entry)` by 2 m/s. Deriving all
six uniformly would have moved two published prices under a release that claims
to move none. They stay as literals with the mismatch tabulated beside them.
**Reconciling those two is a real question and a separate release**, because it
changes what a kilogram of platinum is worth at GEO and in LEO.

⚠️  **`math.exp`, not `np.exp`.** `rocket.py` is the vectorised entry point and
this is the scalar one, and they are not interchangeable: the consumer argues
its releases from bit-identity and the two libraries may round the last bit
differently. Do not unify them.

**Pinned bit-exact.** `tests/test_delivery.py` holds all fourteen headline
values to full `repr` precision, captured by running the original
implementation before a line was edited — not a regression net taken
afterwards. An exact `==`, because a tolerance would defeat the purpose.
Proved able to fail by perturbing the arithmetic, typing a literal into a chain,
and collapsing the `None`/`[]` distinction.

⚠️  **CONSUMER SURFACE WIDENED, and it is a new shape.** Four names joined
`tests/test_consumer_contract.py`, and they are imported by economicspace's
**Stage 2**, not its Stage 3 adapter. Stage 2 is the first stage to reach this
package, so a name dropped here now fails a pricing stage that runs before the
adapter does, and the traceback will not mention Stage 3.

⚠️  **REPIN economicspace**, in the FIVE places it now types the tag:
`requirements.txt`, `_MASTER_PIP_SPEC` in `build_master.py`, `_PIP_SPEC` in
`modules/transportation.py`, the same in `modules/mineral_value.py` (new with
this release), and the README sentence naming it.

### 0.2.0 - 2026-09-17

Data contract `pipeline_version` **1.14.0 → 1.15.0**. A sixth reference table
was added, so **every output CSV changed**: the stamp is a column and it moved
on all of them. No pre-existing VALUE moved — the five inherited tables are
byte identical to the 1.14.0 build once the two provenance columns are
stripped.

⚠️  **REPIN economicspace.** It installs this package from a pinned tag in
`requirements.txt` and `_MASTER_REQUIRED`, and until that tag moves it keeps
building against 1.14.0. See [Changing a row](README.md#changing-a-row).

⚠️  **The recorded reference platform for the summary hash moved**, from Python
3.14 / numpy 2.5.2 / pandas 3.0.5 to Python 3.13 / numpy 2.2.6 / pandas 2.3.3,
because that is the machine this release was cut on.
`transportation_summary.csv` runs through `exp()`, so its byte hash belongs to
a host, and `test_summary_hash_on_the_reference_platform` skips anywhere else.
To record it on the older environment instead, run `python
tools/refresh_reference.py` there before tagging. It does not affect the six
reference tables, which are byte identical on every platform and checked on
every CI leg.

#### A sixth table: `environments`, 23 destinations

Solar flux, array mass factor, blackbody temperature, cycle period, eclipse
fraction, dark period, mass, mean radius, surface gravity, escape velocity,
conjunction range and one-way light time, from Mercury orbit at 0.387 AU to the
Jupiter Trojans at 5.204. Ten rows are named bodies rather than classes, and
eight of those have had a spacecraft at them.

The argument for it: the other five tables price a kilogram and none of them
knows WHERE, while three rows already sitting in `operational_costs` are
functions of heliocentric distance alone.

- "Power system specific mass" is 60 W/kg and its unit string is careful to say
  *at 1 AU*. What it could not say is what to do about it.
  `solar_array_mass_factor` is r², so 7.3x at the main belt.
- The eclipse FRACTION was already tabulated; what sizes a battery is the dark
  PERIOD, and the two barely move together. 38% of a 93-minute LEO orbit is a
  35-minute battery; 50% of a lunar synodic day is a 354-hour one — a third
  more of the cycle, 604 times the stored energy, 341 kg of battery at this
  dataset's own 104 usable Wh/kg.
- "Autonomous mining control & AI (NRE)" is a $200M line that exists because
  teleoperation stops working past a light-second. `one_way_light_time_min`
  says where that is: 1.3 s at the Moon, 22 min at Mars, 35 at the belt.

Every column that can be derived is derived, from the values a mission actually
measures — a distance, a mass, a radius, a rotation period, an illumination
fraction — so a row cannot disagree with itself.

⚠️  **The derivations use only multiply, divide and `sqrt`**, which IEEE 754
requires to be correctly rounded. That is what puts `environments.csv` in the
byte-identical-everywhere contract rather than in the summary's few-ULP one,
and `tests/test_schema.py` parses the module and fails on an `exp`, a `pow` or
a `**`. Add a transcendental here and the file changes contract silently while
still looking correct on the machine that wrote it.

#### `validate` can now be heard, and can now fail

It returns its findings as a list, `strict=True` raises `ValidationError`, and
every finding carries a level: `WARN` for a row that looks wrong, `NOTE` for
one that is merely unusual. `spacecost validate --strict` is the gate, and CI
runs it.

⚠️  **No band changed.** What changed is that anything reads them. Every
finding went to `say()`, which is silent unless a caller sets verbose, and
`build_catalog` calls the validator on every build — so the default path ran
every check and threw the answer away. `build_catalog` still discards them
deliberately, because a build must not die over a speculative row; the gate is
the CLI and CI.

The strict flag ignores NOTEs on purpose. The g-load line fires on the
committed tables every single run, and a gate that fails on it is a gate
somebody switches off.

**New checks**, all for failures that produce no error at all: duplicated keys
(a duplicate name turns `.set_index(...).loc[...]` from a row into a frame, and
`mission_cost_breakdown` does exactly that lookup twice), the environment
bands, and a NOTE when a `reference_year` is more than three years old.

#### `tests/test_schema.py`, new

That every row of a table carries the same keys, that keys are unique and
unpadded, that `_LIVE_BLENDS`, `_THRUSTER_SYSTEMS` and every `yfinance_proxy`
still name rows that exist, that the environment derivations recompute, and
that the committed tables trip no WARN.

The key-set check is the one to keep. `pd.DataFrame(list_of_dicts)` takes the
UNION of the keys, so one row spelling a column differently gets NaN in the
real column and a new column nobody reads — silently — and then falls out of
every band that filters on the real one. The row most likely to carry a typo is
the one somebody just added.

#### The query helpers stop reading the rocket equation literally

BEHAVIOUR CHANGE, and it moves the top of the ranking. The propellant table
carries two columns whose whole purpose is to stop the arithmetic being
believed, and `cheapest_propellant_for` read neither.

**Propellantless rows are excluded by default.** A sail has no propellant, so
its Isp is infinite, so the mass ratio is 1, so any Δv costs exactly $0.00 —
and the three sail and tether rows swept the top three places of every ranking
this package has ever returned, including the one `spacecost propellant 6500`
printed. `PROPELLANTS_REFERENCE` says at the flag itself that a sail's
characteristic acceleration is ~0.1 mm/s² and that sizing one needs a
thrust-limited model this package does not have; `validate` already excluded
them from its bands for the same reason. `include_propellantless=True` brings
them back.

**The low-thrust Δv penalty is applied.** `dv_penalty_factor` is 1.5 on every
electric row because a milli-newton stage spirals rather than burns, and a
spiral costs strictly more Δv — LEO escape is ~3.2 km/s impulsive and ~7
spiralling. It is worth real places rather than a rounding: 17 of 38 ranked
rows move at 6,500 m/s, 25 at the main-belt 10,500, where it costs VASIMR first
place outright.

The penalised value is RETURNED, in `effective_dv_m_per_s`, not applied out of
sight. Silently costing a different Δv from the one the caller named would be
its own quiet defect.

`mission_cost_breakdown` takes the same penalty, and returns
`dv_penalty_factor` with both effective Δv values. Every default it ships with
is chemical and carries 1.0, so **the worked example does not move**; a test
asserts that the two paths return identical dicts for methalox.

⚠️  **`build_transportation_summary` does NEITHER, and must not start.** It is a
raw cross-join, and economicspace's Stage 4 applies the penalty itself when it
reads it — applying it in both places charges 1.5x twice, which is 2.25x, with
nothing raising. If your caller already applies it, pass
`apply_dv_penalty=False`. `tests/test_query.py` asserts the asymmetry from both
ends so it cannot drift shut.

#### Each table is now held against itself

Three relationships the data has always had and nothing has ever checked. All
of them are clean today, which is exactly when to write a check down.

- `usd_per_kg_to_leo` restates `list_price_usd / payload_leo_kg`, and all three
  sit on one very long row twelve columns apart — which is what makes raising a
  price and forgetting the $/kg beside it the single most likely way that table
  goes wrong. All 36 rows agree to within a rounding. WARN band, 1% tolerance
  because the stated $/kg are whole dollars.
- `operational_costs` and `storage_systems` both carry a `value` with a
  `range_low` and `range_high` around it, and nothing checked the point
  estimate against its own bracket. A value outside its own range is not a wide
  estimate, it is a stale edit or a swapped pair — and a swapped bracket prints
  as a perfectly ordinary row. 64 bracketed rows, all consistent.
- `exhaust_vel_m_per_s` restates `isp_vac_s * g0`, and `ref_cost_usd_per_L`
  restates `ref_cost_usd_per_kg * density_kg_per_L`. Source invariants, held in
  `tests/test_schema.py`.

The mass driver is the instructive exception on the second of those: it is
stated the other way round, from a 3,000 m/s muzzle velocity, with its Isp
derived and rounded to a whole second. So that check carries a rounding
tolerance rather than a float epsilon, and the reason is written down beside
it.

`validate` gained a `storage_df` parameter for the range check. It is
positional and optional, after `environments_df`; `strict` became **keyword
only** in the same edit, so that a frame can be appended to the positional list
later without turning somebody's `True` into a DataFrame argument.

#### `tests/test_prices.py`, new: the live path, offline

The `--live` path had no test at all. It is off by default, every committed
file is an offline build, and `fetch_yfinance_fuel_prices` catches every
per-ticker exception and returns an empty frame — so a renamed ticker, a
changed quote unit or a broken conversion degrades to "reference prices" with
no error anywhere.

The weekly canary answers whether Yahoo still serves the tickers, and it cannot
run on a pull request. This file is the half that can: a stubbed `yfinance` in
`sys.modules`, quotes chosen as round numbers so an expected value is worked
out in the assertion rather than copied from a previous run, and coverage of
the three unit conversions, the latest-close selection, the mixture weighting,
a single dead ticker, and the extra not being installed at all.

`LITRES_PER_BBL` is checked against `42 * LITRES_PER_GAL`, because they are
separate constants under separate helpers and nothing held them to the same
world.

#### A reference row was reading a mutable config singleton

`OPERATIONAL_COSTS_REFERENCE`'s "Contingency reserve" row was literally
`CONFIG.contingency_fraction * 100`, evaluated at import against the
module-level dataclass instance. Two consequences, and neither raised:

- A build with `SpacecostConfig(contingency_fraction=0.45)` charged 45% in
  `mission_cost_breakdown` and wrote **20.0** into this row of the CSV beside
  it, so the catalog reported a contingency the build had not used.
- `CONFIG` is mutable, so assigning to it after import moved the dial without
  moving the table.

The two are different things and the fix is to stop pretending otherwise. The
row is now the literal **20.0** — it is a cited industry-standard figure sitting
in its own 15-50% band, the same kind of datum as every other row in that
table. `contingency_fraction` is a dial on one mission's arithmetic. They agree
at the default, and `validate` now emits a NOTE when a caller's config makes
them disagree: `validate(..., config=cfg)`, which `build_catalog` passes
automatically.

NOTE and not WARN, because a first-of-kind mission at 45% is legitimate. The
caller is just not entitled to be surprised by it later.

**No output byte moved**: `0.20 * 100` is exactly `20.0`, which is precisely
why nothing noticed. `tests/test_schema.py` therefore checks the SOURCE — no
reference table may read `CONFIG` at all — rather than the value.

#### Three figures were restated in two files

`storage_systems` and `operational_costs` overlap by design: the first is the
taxonomy and the citations, the second is what economicspace's Stage 4 actually
reads, and `load_storage` tells you to add a figure to both. Three were obeying
that instruction by being typed twice — RTG specific power, the eclipse
fraction, and the volatile containment mass — each a literal value AND a
literal range in two files, agreeing only because nobody had edited one yet.

CITATIONS.md states the principle at the top of the file: two copies of one
measurement is a defect waiting to happen, because one of them gets updated.

`storage.py` now reads all three from the ops rows through `_mirrors_ops`.
Direction matters: ops is what Stage 4 consumes, so ops is the authority and
storage mirrors. Renaming an ops category raises a `KeyError` at import rather
than silently unlinking the two, which is the whole point of doing it by lookup
instead of by comment. The `unit` strings still differ between the tables —
that is presentation, and only the numbers are shared.

**No output byte moved**; the values were already equal.

And the half that is not tautological: a test now flags any ops/storage pair
that shares a value AND both range bounds without being declared as a mirror.
That catches the fourth one, copy-pasted in some future edit. It matches on all
three numbers because a bare value collision is ordinary — several unrelated
rows happen to be 5, or 0.5, or 100 — while three agreeing is a copy.

#### Dead imports, one of which argued against its own module

`tables.py` imported numpy and never called it, which reads as though the
module does array work. It deliberately does not: the summary loop stays scalar
because `np.exp` dispatches a different SIMD kernel for an array, and
`summary_meta.json` records a scalar-path hash. An unused import there argued
the opposite of the comment three lines below it.

Removed, along with `os` in `cli.py` and `Dict` in `propellants.py`. Two tests
in `tests/test_quiet.py` keep them out: a general unused-import scan, and a
specific one asserting that `tables.py` reaches for no array library at all —
which is the shortest way to state the vectorisation decision.

#### Smaller

`validate` gained a keyword-only `config` parameter for the contingency check.
`load_storage`'s docstring now says to mirror rather than to retype.
`fuel_mass_fraction` and `_blend` are held to the same answer for every blend
that has both, since they are two implementations of `1/(1+O/F)` over one
shared `_OF_RATIOS`.

#### Fixes

**`isru_return_propellant` was documented backwards.** The comment said the
propellant's $/kg "drops to" the on-site processing cost. It does not: $50/kg
on site is two hundred times what methalox costs on Earth, so the propellant
line goes UP. What ISRU saves is the LAUNCH — return propellant made at the
destination is not dead mass on the outbound leg, so it is neither lifted nor
pushed through the outbound burn. On the worked example that halves launched
mass, 36.5 t to 17.2 t, and the total falls despite the propellant line rising
two hundredfold. Anyone reading the old sentence would have expected the
propellant line to fall and gone looking for a bug when it did not. The model
was right; the sentence beside it was not, and the test now asserts the
counter-intuitive direction on purpose.

**The worked example printed a 1.5x penalty as "2".** One `,.0f` formatted
every float in the breakdown, which was right while every value was dollars or
kilograms and wrong the moment one of them became a RATIO. Values below 100 now
print to two decimals.

**`.gitattributes` named `reference/SUMMARY_SHA256`**, which `summary_meta.json`
replaced. A rule for a path that does not exist is not inert — it reads as if
something is pinned when nothing is. Replaced with `*.json text eol=lf`, which
is what that directory's JSON actually wants.

**`cheapest_launch_to` no longer ranks vehicles that cannot reach the
destination.** BEHAVIOUR CHANGE. Electron, Vega C and Alpha carry nothing
beyond LEO, so their `payload_gto_kg` is 0 and their `usd_per_kg_to_gto` is
NaN; the filter was `payload >= min_payload_kg`, which at the default 0 is
`0 >= 0`. All three were ranked in "cheapest to GTO", sorted last because
pandas puts NaN last, and so invisible until somebody asked for more rows than
there were real answers. A price of "not at any price" must not sort against a
price.

**One mixture ratio per blend, not two.** `prices.py` reconstructed the kerolox
and methalox fuel fractions from its own copies of 2.30 and 3.60, which
`propellants.py` also holds. Retuning a blend would have left the live path
pricing the OLD mixture — in a `--live` build only, with both numbers
plausible, and nothing saying so. Both now read `_OF_RATIOS`.

**A live quote that matches no reference row now warns** instead of being
skipped in silence. The symptom otherwise is `price_basis` reading "reference"
on a row the caller asked to be live, which is exactly what an offline build
looks like.

**The summary cross-join is 4x faster**, 2.9 s to 0.7 s, by unpacking the
segment and propellant frames once instead of calling `iterrows()` three deep —
47,232 Series rebuilt to perform 39,852 multiplications.

⚠️  **The arithmetic was deliberately NOT vectorised.** One numpy call would be
faster still and would change the output bytes: `propellant_mass_for_dv`
reaches `np.exp`, and numpy dispatches a SIMD kernel for an array that is not
the scalar path. The committed hash is a scalar-path hash. Verified byte
identical against the pre-change build.

#### Automation

**`tools/refresh_reference.py`**, new: regenerates `reference/` and writes
`summary_meta.json` including the platform block, which until now was
hand-maintained. A stale platform block does not fail —
`test_summary_hash_on_the_reference_platform` SKIPS when it does not match the
running host, so a wrong block turns the strictest test in the suite into a
no-op, silently, on every machine.

`--check` reports drift and is a CI step. It compares the portable half (the
six tables, the sample, the row count and stride) and reports the platform
block as information rather than as staleness — otherwise it would fail on
every CI leg but one and be switched off within a week.

**CI gains a strict validation gate and a weekly live-price canary.** The
`--live` path is exercised by nothing on a normal run: it is off by default and
every committed file is an offline build, and `fetch_yfinance_fuel_prices`
catches every exception per ticker and returns an empty frame, so a renamed
ticker or a changed quote unit degrades to "reference prices" in silence. The
canary fetches for real on a schedule and fails if a quote is missing or lands
outside $0.05-$50/kg, which is a unit error rather than a market move.
Scheduled and manual only, so a third-party outage can never block a merge —
and NOT `continue-on-error`, because a canary that cannot go red is a cron job.

### 0.1.1 - 2026-09-07

Data contract `pipeline_version` **1.14.0**, unchanged. No table row moved and
no output byte moved.

**Adds `validate_tables`, a second name for `validate`.** Both are the same
function; prefer the longer one anywhere your build rewrites source.

The reason is concrete. economicspace concatenates its four stage modules into
a single file and resolves name collisions with a whole-word regex over the
entire text -- comments and string literals included. Module 2 there also
defines a `validate`, so `from spacecost import validate as _v` had the
IMPORTED name rewritten and then failed against a package with no such
attribute. Aliasing the local name does not help: the imported name is still a
bare word. The fix has to be a name that does not collide.

⚠️  **Found by installing the pinned tag into a clean virtualenv**, not by the
test suite, which imports the working tree and so could not see that `v0.1.0`
predated the fix. A tag is what consumers actually get; test that, not only the
tree.

### 0.1.0 - 2026-09-07

First release. Data contract `pipeline_version` **1.14.0**, unchanged.

Extracted from Module 3 of
[economicspace](https://github.com/loggger101/economicspace) at commit
`b0b18b2`. The extraction sliced source line ranges rather than re-typing
anything, so every reference row and every citation crossed over byte for byte,
and `tests/test_parity.py` is the evidence: all six output CSVs are byte
identical to the ones that module produces, hashes included.

**No table row changed. No output byte changed.** What changed is packaging:

- the package no longer prints on import, and no longer creates a directory on
  import. Every `print` became `say`, which is silent unless
  `set_verbose(True)` or the CLI asks otherwise
- `use_yfinance` now defaults to **False**. A build is deterministic and
  offline unless the caller asks for the network, and `yfinance` moved to an
  optional extra. This is a **default flip**, and the only behavioural
  difference in the release: a configure-nothing build now resolves all 41
  propellants to reference prices, where upstream three of them would be live
- output defaults to `./spacecost_data`, reading `SPACECOST_OUTPUT_DIR`, where
  upstream defaulted to a Colab path and read `ASTEROID_PIPELINE_OUTPUT_DIR`
- `build_transportation_catalog` is now `build_catalog`, and takes a
  `catalog_date` argument that pins the provenance stamp so two builds can be
  compared without midnight reading as a defect. The old name is kept as an
  alias
- added: a CLI (`spacecost build`, `show`, `propellant`), a test suite, and
  `reference/`, the five tables as committed CSVs for anyone who wants the data
  without running Python

**A portability finding, from CI on the first push.** The five reference
tables are byte-identical on Linux and Windows across Python 3.9, 3.12 and
3.14. The composite summary is not, and cannot be: three of its columns are
rocket equation, so they run through `exp()`, which is the platform libm and
numpy's per-architecture SIMD kernels, and neither is required by IEEE 754 to
be correctly rounded. Linux 3.9 and 3.12 agreed with each other while 3.14
differed, which is a numpy version picking different kernels rather than an OS
difference.

That is a property of floating point, not a defect, and it is not filed as one.
The contract is stated at the strength each file can actually carry: the tables
are compared byte for byte everywhere, the summary is compared by VALUE to
within 1e-12 relative, and its byte hash is recorded together with the platform
it was taken on and checked only there.

The composite summary is 7.4 MB and is not committed.
`reference/summary_sample.csv` is a 411-row stride sample at full precision and
`reference/summary_meta.json` carries the row count, the hash and that
platform.

## Where the rest of the history lives

The section below is the **table-level** record: what changed in which stamp,
which config fields and output columns each added. It is complete, all 21
stamps, and it is the authority for what a given `pipeline_version` contains.

⚠️  **It is not the whole story, and the rest is deliberately not copied here.**
Seven of these releases shipped jointly with the model that consumed the
tables, and those release notes carry the *measurements that motivated the
table change* -- what moved, by how much, and on what population. Those are
measurements of that model, not facts about these tables, so they stay where
they were made. Naming one authority is the alternative to having two that
drift.

Read them at
[economicspace/versions.md](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md):

| this stamp | the release note that explains why |
|---|---|
| `1.9.0` | `calc v1.11.0 / transportation v1.9.0` -- tankage is only ~0.7% of launch mass and still changes which propellant wins |
| `1.10.0` | `calc v1.12.0 / transportation v1.10.0` -- why the thruster device is separate from the propellant, and what a COPV costs at 22.9% tankage |
| `1.11.0` | `calc v1.14.0 / transportation v1.11.0` -- the storage figures behind the eclipse power term |
| `1.12.0` | `calc v1.15.0 / transportation v1.12.0` |
| `1.12.1` | `calc v1.17.7 / transportation v1.12.1` -- the `.astype(bool)` flag fix, which lives in a function Stage 4 never calls |
| `1.13.0` | `calc v1.18.0 / transportation v1.13.0` -- three reference rows for a Mars-orbit depot |
| `1.14.0` | `calc v1.19.0 / transportation v1.14.0` -- four reference rows for a geostationary depot |

## Data contract history

Every `pipeline_version` stamp these tables have carried, from `1.2.0` to
`1.15.0`. It is the measurement record: what changed in which release, what
each number used to be, and which release added which output column.

**This is the only copy.** The entries below were written while the tables were
Module 3 of [economicspace](https://github.com/loggger101/economicspace), and
that repo held them until 2026-09-07; it now points here, because two copies of
one measurement record is a bug and the tables are this package's. Nothing was
altered in the move, and nothing was dropped -- checked token by token with
that project's `verify_docs.py --before`, 874 distinctive numbers, none lost.

⚠️  **Read them as history, not as instructions.** They describe
`modules/transportation.py`, so file paths and cross-references in them point
into that project. The numbering is continuous across the move: a catalog on
disk stamped `transportation 1.9.0` was written by the tables this package
versions as data contract `1.9.0`.

⚠️  **The schema half is the part with no other home.** Which release added
`tank_kg_per_L` and which added the thruster columns is what tells you whether
an archived CSV can answer the question you are asking of it.

**`1.2.0`  initial release.**

**`1.2.1`  May 2026 source audit.** Launch prices re-cited; hydrazine
$700 → $75/kg, xenon $1.5k → $10k/kg, argon $1 → $10/kg, H3 LEO 6.5 → 16.5 t,
SLS $2.5B → $4.1B, Falcon 9 $70 → $74M, and every `notes` field source-tagged.

**`1.2.2`  second-pass sanity sweep.** SLS LEO 42 t → 105 t (42 was the TLI
figure) with the $/kg recalculated; Falcon Heavy LEO 63.8 t → 57 t, to match
the partial-reuse $97M price; xenon density 5.4 → 2.0 g/cm³, 5.4 being
physically impossible; a caveat on Starship's 27 t escape figure, which assumes
orbital refuelling; and citations added to the crew and mining-payload-recurring
rows.

**`1.2.3`  third-pass deep audit.** Falcon 9 GTO 8.3 t → 5.5 t (8.3 was
expendable and the row is reusable) and escape 4.0 t → 2.5 t (4.0 was
Mars-transfer, not C3=0 reusable); a rocket-equation bug fixed in
`mission_cost_breakdown`, where outbound propellant now correctly includes
return-propellant dead mass when ISRU is off, having understated launch mass by
~110% in the worked example; an unused `Optional` import removed; and the blend
maths hand-verified: rho_kerolox 1.015, rho_hydrolox 0.361, rho_methalox
**0.833**, rho_MMH/NTO **1.159** kg/L, all consistent.

**`1.2.4`  uncrewed autonomous-only mission model.** The
`Crew (if crewed mission)` row ($400M per crew-year) is replaced by
`Autonomous mining control & AI (NRE)` at $200M per programme, so every
downstream Stage 4 cost cascade is uncrewed by design with no life-support or
crew-habitat mass anywhere.

**`1.2.5`  portability, no change to any number produced.** `output_dir`
defaults via `_default_output_dir()` instead of a hardcoded
`/content/asteroid_pipeline`, which on Windows silently resolved to
`C:\content`; stdout and stderr forced to UTF-8 before the first print, the
emoji progress output having crashed cp1252 consoles instantly; and the
`RUN & PREVIEW` block moved under a main-guard so importing the module no longer
triggers a full run.

**`1.3.0`  realism audit.** Two additions, both consumed by calc v1.4.0.

- New `dv_penalty_factor` column on `PROPELLANTS_REFERENCE`. The rocket equation
  does not care about thrust, but trajectories do: a milli-newton electric stage
  cannot fly the impulsive burns `DELTA_V_REFERENCE` assumes, and spiralling out
  of LEO costs ~7 km/s against ~3.2 impulsive. Chemical systems carry 1.0,
  electric 1.5. Without it, Isp 3,000 s wins the payload cascade on a Δv budget
  it cannot achieve.
- New `OPERATIONAL_COSTS` row `Return capsule recurring cost` at $150k/kg.
  Stage 4 was billing the return capsule at the $300k/kg mining-payload rate,
  pricing a parachute-and-heat-shield can as regolith-contact machinery.

New output column on `propellants.csv`: `dv_penalty_factor`.

**`1.4.0`  IN-SPACE DELIVERY ARCHITECTURE.** Reference data for selling the
mined material at an in-space destination instead of flying it down. Paired with
mineral_value v1.3.0 and calc v1.5.0. Additive, so every number a v1.3.0
`earth_surface` run produced is unchanged.

- Six new `DELTA_V_REFERENCE` segments: the delivery ladder above LEO (TLI
  **3,150** / NRHO insertion 450 / LEO to NRHO 3,600 m/s) and the three asteroid
  return legs quoted at v_inf = 3 km/s (LEO propulsive **3,626**, cislunar
  Oberth capture 944, LEO aerobraked 100 m/s). The LEO-to-NRHO figure is what
  Stage 2 integrates to price material sold at a cislunar depot.
- Three new `OPERATIONAL_COSTS` rows: `Berthing adapter recurring cost`
  ($60k/kg, replacing the re-entry capsule for in-space delivery),
  `Depot berthing & handover operations` ($2M, replacing the $15M Earth recovery
  campaign) and `FAA Part 450 licensing (launch only)` ($1.2M, no re-entry
  licence).

The headline physical result these encode: cislunar is BOTH cheaper to reach
from an asteroid than LEO (960 against **3,590** m/s, because capture can take
the Oberth benefit and NRHO is barely bound) AND worth more per kg on arrival.
Earth's surface is the cheapest to reach and worth the least.

**`1.5.0`  SURFACE DESTINATIONS.** Reference data for delivering to a lunar or
Mars surface base. Paired with mineral_value v1.4.0 and calc v1.6.0. Additive
again; no existing number changed.

- Eight new `DELTA_V_REFERENCE` segments: the lunar descent chain (TLI to LOI
  900, NRHO to LLO 730, LLO to surface 1,870, and the LEO-to-lunar-surface total
  of 5,920 m/s) and the Mars chain (TMI 3,600, entry to surface retropropulsion
  800, plus the surface-to-LMO **4,100** and LMO-to-Earth 2,100 return legs).
- One new `OPERATIONAL_COSTS` row, `Surface lander recurring cost` at $200k/kg:
  a lander is active where a re-entry capsule is passive, so it sits above the
  $150k/kg capsule and below the $300k/kg mining rig.

The Moon is the awkward case these numbers expose: it is the CLOSEST destination
and among the most expensive to land on, because there is no atmosphere and
every metre per second of the 5,920 m/s from LEO is paid propulsively. Mars is
four times further in Δv terms from Earth and gets most of its arrival braking
free from an atmosphere.

**`1.6.0`  data for the modelling gaps calc v1.7.0 closes.** Additive; no
existing number changed.

- `Electric thruster + PPU specific mass` 8 kg/kW and
  `Electric propulsion efficiency` 0.60. Together with the existing
  power-system row these make low-thrust TRIP TIME computable:
  T = 2·eta·P/(Isp·g0), and a burn lasting m_prop·(Isp·g0)²/(2·eta·P). Until now
  electric propulsion paid a Δv penalty but flew instantly and drew no power.
- `Water liberation energy (bound water)` 2,500 Wh/kg. C-type water is bound in
  phyllosilicates and has to be baked out; the pipeline was extracting it for
  free.

**`1.7.0`  data for calc v1.8.0's rig terminal value, in-space manufacturing,
reliability and boil-off models.** Additive.

- New `boiloff_pct_per_day` column on `PROPELLANTS_REFERENCE`. Hydrolox at
  0.05%/day is the one that bites: over a 5-year mission that is 2.5× the return
  propellant, which is exactly why no flown mission has ever done a deep-space
  arrival burn on hydrolox after a multi-year cruise. Storables and the
  electrics are 0.
- Six new `OPERATIONAL_COSTS` rows: launch reliability 0.97, spacecraft MTBF
  30 yr, first-of-kind mining success 0.75, rig service life 15 yr, rig salvage
  fraction 0.50, and in-space plant throughput 100 kg/yr per kg of plant.

**`1.8.0`  two rows for calc v1.9.0's reliability-growth model.**
`Mining reliability growth exponent` 0.30, the Duane alpha at the bottom of
MIL-HDBK-189's active-growth band, appropriate for hardware that flies once
every few years with no test fleet; and
`Mining system mature success probability` 0.95, the asymptotic ceiling, mature
spacecraft mechanisms running 97-99% while a continuously-operating excavator is
harder than a one-shot deployment.

**`1.8.1`  first-of-kind mining success recalibrated 0.75 → 0.85.** The v1.7.0
note cited three failures and none of the successes; the full regolith-contact
record is 11/13. The notes now list the whole tally, both ways of counting
Hayabusa, and why sustained-operation risk is not double-counted here.

**`1.8.2`  the electric stage was flying on hardware nobody had to buy.** New
ops row `Electric propulsion system recurring cost`, $1.5M per kW of thruster
plus PPU, NEXT-C anchored, range $0.5-3M/kW. calc v1.7.0 put the electric
stage's array and thruster into the ROCKET EQUATION and never into any cost
line, so a 309 kW / 14-tonne EP system was free, and once calc v1.10.0 stopped
selecting missions by "cheapest", electric propulsion won everywhere. The array
is priced off the existing $800/W power-system row; this row covers only the
propulsion train. Adds one category, to 35.

**`1.9.0`  CATALOG COMPLETENESS AUDIT.** Full write-up:
[calc v1.11.0 / transportation v1.9.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1110--transportation-v190). The
three reference tables held what somebody happened to list rather than what
exists, and the omissions all ran in the same direction. Propellants 7 → 40
(sixteen additions that have flown and were simply absent, seven in development,
nine concepts); tank mass DERIVED rather than ignored, via new `storage_class`
and `tank_kg_per_L` columns; new `status` / `trl` / `restartable` /
`propellantless` / `isru_feed_kg_per_kg` / `isru_feed_material` / `first_flight`
columns; launch vehicles 12 → 36, including eight non-rocket concepts; new
`launch_type` / `origin` / `trl` / `max_accel_g` / `tanker_flights_for_escape`
columns; a new `STORAGE_REFERENCE` table of 20 systems exported as
`storage_systems.csv`; and a new ops row `RTG specific power` at 5.0 W/kg, which
finally gives the RTG cost row (present since v1.2.0 and never read by anything)
a consumer in Stage 4.

⚠️  `STORAGE_REFERENCE` is the table calc v1.14.0 later had to move into
`OPERATIONAL_COSTS` wholesale, because Stage 4 does not load
`storage_systems.csv` and the whole thing was documentation. See v1.11.0 below.

**`1.10.0`  realism audit of the v1.9.0 tables.** Full write-up:
[calc v1.12.0 / transportation v1.10.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1120--transportation-v1100).
Three changes, two of which move every number: a `_THRUSTER_SYSTEMS` block
supplying `thruster_kg_per_n`, `thruster_efficiency` and `thrust_scaling` per
technology, so the DEVICE is modelled and not only the propellant; a new ops row
`Power processing unit specific mass` at 4.7 kg/kW, splitting the lumped
8 kg/kW figure, because a per-kW number cannot express a per-newton constraint;
argon split into `ArgonSC` and `ArgonLIQ`, the row having carried a cryogenic
liquid's density with an ambient gas's zero boil-off and its own two comments
contradicting each other three lines apart; and a new ops row
`Propellant tank recurring cost` at $6,000/kg, Centaur-derived, tank MASS having
existed since v1.9.0 with nothing ever buying one.

Propellants 40 → 41 (23 operational, 8 development).

**`1.11.0`  the reference DATA was right and unreachable.** Full write-up:
[calc v1.14.0 / transportation v1.11.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1140--transportation-v1110). Four
new `OPERATIONAL_COSTS` rows, not one of them a new measurement: every figure
already existed in `STORAGE_REFERENCE`, where it had sat behind a
"Not modelled in Module 4" note since v1.9.0, and Stage 4 loads
`operational_costs.csv` and does NOT load `storage_systems.csv`. The rows are
`Eclipse / night-side dark fraction` 0.50,
`Energy storage usable specific energy` 104 Wh/kg,
`Power-system row baseline dark period` 0.58 h and
`Volatile cargo containment` 0.05 kg/kg.

No propellant, vehicle or Δv figure moved. Every number Stage 4 produces does,
because it can now read these.

**`1.12.0`  the rig had a calendar life and no duty-cycle limit.** Full
write-up:
[calc v1.15.0 / transportation v1.12.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1150--transportation-v1120). One
new `OPERATIONAL_COSTS` row, `Mining rig maximum trips` 5 (range 2-12), the
missing half of a bound the table has carried since v1.7.0.
`Mining rig service life` is 15 YEARS and Stage 4 turned that into a mission
count by dividing by the stay, so at the ~1.25 yr stay the winning cislunar
mission actually flies, one rig served 12 consecutive campaigns. ⚠️  **A
judgement, and the row says so at length**: nothing has ever mined an asteroid
twice, so it is bracketed between terrestrial mining plant and the flight record
for regolith-contact mechanisms, and 5 is the optimistic reading of both.

No propellant, vehicle, Δv or storage figure moved.

**`1.12.1`  one line in `validate()`, and no table row moved at all.** Full
write-up:
[calc v1.17.7 / transportation v1.12.1](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1177--transportation-v1121). The
two propellant sanity bands selected their rows with
`~propellant_df["propellantless"].astype(bool)`, correct today ONLY because
every one of the 41 rows states the flag, so pandas infers dtype `bool`. Add a
row that omits it and the column comes back `object` with a NaN, which
`.astype(bool)` reads as **True**: the new row would be silently classed as a
sail and dropped from both bands, i.e. the two checks would stop covering
exactly the row most likely to be new and wrong. Now `.ne(True)`, resolved once
and read twice.

⚠️  Changes no exported column and no CSV, so **Stage 3 does not need re-running
for this, and should not be**: a Stage 3 run re-fetches live yfinance prices,
which moves `cost_usd_per_kg` and with it every Stage 4 baseline. The on-disk
`propellants.csv` keeps `1.12.0` until Stage 3 is next run for its own reasons.
Same call, and the same reason, as catalog v1.1.1.

**`1.13.0`  three Δv segments for a Mars-orbit depot.** Full write-up:
[calc v1.18.0 / mineral_value v1.8.0 / transportation v1.13.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1180--mineral_value-v180--transportation-v1130).
`DELTA_V_REFERENCE` gains "Mars arrival → 1-sol orbit (MOI)" at **900 m/s**,
"LEO → Mars 1-sol orbit depot" at **4,500**, and "1-sol Mars orbit → Earth
(TEI)" at **900**. No column, no field, and no existing row changes.

These exist because Module 2's `_DELIVERY_LEGS` states the invariant that every
Δv it charges appears in this table. Module 4 reads none of them; it derives its
Δv from orbital elements, and this table is the citation home and the
cross-check. The cross-check earns its keep: computing capture into a 200-km
orbit from the same geometry gives **2.10 km/s**, reproducing the
independently-sourced "Low Mars orbit → Earth (TEI)" row of 2,100 m/s that has
been in this table since v1.5.0.

⚠️  The three rows do not reach `delta_v_segments.csv` until Stage 3 is next
run, and Stage 3 should **not** be run for this: it re-fetches live yfinance
prices and moves every Stage 4 baseline. Nothing downstream reads the table, so
nothing is waiting on it. Same call, and the same reason, as v1.12.1 above.

**`1.14.0`  four Δv segments for a geostationary depot.** Full write-up:
[calc v1.19.0 / mineral_value v1.9.0 / transportation v1.14.0](https://github.com/loggger101/economicspace/blob/notes-v1.105.0/versions.md#calc-v1190--mineral_value-v190--transportation-v1140).
`DELTA_V_REFERENCE` gains "LEO → GTO (perigee burn)" at **2,455 m/s**,
"GTO → GEO (circularise + plane change)" at **1,836**, "LEO → GEO depot" at
**4,291**, and "GEO → Earth (deorbit to entry)" at **1,488**. No column, no
field, and no existing row changes.

The 1,836 is the row to read the notes on. It is one burn doing two jobs, and
the plane change is bought by the law of cosines rather than added: coplanar it
would be 1,478, so **358 m/s of the GEO price is the latitude of the launch
site**. Module 4 carries a different figure, 1,730, for the same burn on an
arriving asteroid, which comes in near the ecliptic at 23.44 deg rather than
off a 28.5 deg parking orbit. They are not meant to agree.

⚠️  Does not reach `delta_v_segments.csv` until Stage 3 is next run, and Stage 3
should not be run for it. Same call, and the same reason, as v1.13.0 above.

**`1.15.0`  a sixth table, `environments`.** The first entry in this record
written here rather than inherited: 23 destinations carrying solar flux, array
mass factor, blackbody temperature, cycle period, eclipse fraction, dark period,
mass, mean radius, surface gravity, escape velocity, conjunction range and
one-way light time, 0.387 AU to 5.204 AU. New file `environments.csv`.

**No existing row changed and no existing column moved.** What moved on the
other five files is the `pipeline_version` stamp, which is a column on every
one of them, so their bytes differ from 1.14.0 and their VALUES do not.

⚠️  **Its derived columns are byte-portable and that is load-bearing.** Every
derivation is a multiply, a divide or a `sqrt`, the three operations IEEE 754
requires to be correctly rounded, so `environments.csv` joins the five
inherited tables in the byte-identical-on-every-platform contract instead of
joining the summary in the few-ULP one. Adding an `exp`, a `pow` or a `**` to
`environments.py` would move it to the weaker contract with no visible symptom
on the machine that wrote the file; `tests/test_schema.py` parses the module
and refuses.

The schema half, which is the part with no other home: an archived CSV stamped
`1.15.0` or later is the first one that can tell you what the sun, the night
and the light lag were like where the kilogram was.

**`1.16.0`  the launch table re-audited, 36 → 76 rows.** Full write-up under
package release 0.4.0 above. Every launch figure is now one number or a
stated range, and a ranged headline is the range's geometric centre. Errors
fixed: SLS Block 1B `operational` → `concept` and $4.1B → $2.65B launch-only
(centre of $2.5-2.8B); Zhuque-3 LEO 21 t → 8 t (the old figure was the
ZQ-3E); Terran R 33.5 → 23.5 t; Nova 5 → 3 t; Vulcan VC6 $110M → $128M (centre
of $110-150M); PSLV-XL escape 1,100 kg → 0.
Falcon 9 (reusable) is unchanged at $4,253/kg; it is no longer what the
delivery prices read.

`operational_costs` gains `Expendable upper stage recurring cost` ($4,800/kg,
range $1,750-$13,400), read by the delivery chains, and
Falcon Heavy (reusable) loses its unsourced 57 t optimistic LEO payload.

The schema half: 20 columns appended to `launch_vehicles.csv`, and
`usd_per_kg_to_*` is derived rather than typed. An archived CSV stamped
`1.16.0` or later is the first that can say whether a launcher could be BOUGHT
(`availability`), how far to trust its price (`price_basis`), and how wide its
uncertainty is. `payload_gto_kg` and `payload_escape_kg` are float from here
on, NaN meaning unpublished.

**`1.17.0`  fairing volumes derived from cited drawings.** Full write-up under
package release 0.5.0 above. `fairing_volume_m3` is the usable payload
envelope, derived in `fairings.py`, and is NaN wherever nothing is published.

The schema half: `fairing_basis` is appended to `launch_vehicles.csv`
(`guide`, `published`, `estimate` or `none`), and every row's `notes` ends with
its fairing source. An archived CSV stamped `1.16.0` or earlier carries
fairing volumes that were typed without a source, and 37 blanks.

**`1.17.1`  two dead citations withdrawn.** Full write-up under package
release 0.5.1 above. No value and no column moved: the `Beneficiation /
on-site processing energy` row and the `HTP` and `HTP / RP-1` rows keep their
numbers, and their `notes` now call them unsourced instead of citing a
classroom worksheet and a defunct vendor page.

**`1.17.2`  twenty-one attributions corrected.** Full write-up under package
release 0.5.2 above. No value and no column moved: 21 `notes` cells across all
six tables now cite what their sources actually hold, or say a figure is a
derivation or unsourced, where they named a document that does not contain it.

**`1.17.3`  four attributions corrected.** Full write-up under package release
0.5.3 above. No value and no column moved: the Psyche and Didymos rows in
`environments.csv` and two Mars rows in `delta_v_segments.csv` now cite what
their sources hold, or say a figure's own source is not recorded.

**`1.18.0`  four values re-pinned to their sources.** Full write-up under
package release 0.6.0 above. Atlas V 551, Minotaur IV (high end) and Pegasus XL
list prices carried to 2026 dollars by CPI-U, and Deep Space Network time
re-derived from the DSN Services Catalog's rate base. No column moved.

**`1.18.1`  four attributions corrected.** Full write-up under package release
0.6.1 above. No value and no column moved: the reliability growth exponent now
cites MIL-HDBK-189C's Table II, Starship's $90M cites Voyager's 424B4
prospectus, and the two hypergolic rows quote DLA's FY2025 standard prices
beside the FY20 basis that can no longer be checked.

**`1.19.0`  two launch prices become bands.** Full write-up under package
release 0.7.0 above. Electron's band is Rocket Lab's reported revenue per launch
for Q1 2025 and Q1 2026 ($7.1M-$9.3M), and Pegasus XL's runs from its list
price to NASA's ICON price ($54M-$76M, 2026 dollars). No column moved.

**`1.20.0`  Falcon Heavy (expendable)'s band reaches NASA's price.** Full
write-up under package release 0.8.0 above. The band's high end is the $178M
NASA paid for Europa Clipper's launch; the centre is $163M, $2,555/kg, and
since that row is the LEO price anchor every delivered price above LEO moves
0.8-5.8%. No column moved.

**`1.21.0`  the lunar descent re-pinned, and an ascent row.** Full write-up
under package release 0.9.0 above. "LLO → lunar surface (descent)" 1,870 →
2,050 m/s and "LEO → lunar surface" 5,920 → 6,100, from Apollo 15-17 as flown
(NASA SP-4029); a new row, "Lunar surface → LLO (ascent)", 1,850 m/s. One row
added (`delta_v_segments` 33 → 34); no column moved.

**`1.22.0`  krypton becomes a band.** Full write-up under package release 0.10.0
above. Krypton's price was an unsourced $300/kg; it is now the geometric centre
of $300 (INL's ~$1/L bulk survey, 2023) and $2,100 (the bottom of SETS Space's
2024 flight-grade quote), $794/kg. No row added and no column moved.
