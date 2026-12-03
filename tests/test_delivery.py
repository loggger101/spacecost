# -*- coding: utf-8 -*-
"""The delivery chains, pinned BIT-EXACT to the implementation they moved from.

WHY THE VALUES ARE HARDCODED.  `spacecost/delivery.py` was moved out of
economicspace's `modules/mineral_value.py` at its pipeline_version 1.9.0, and
that project argues its releases from bit-identity: every in-space commodity
price in its Stage 2 catalog is this arithmetic, and every Stage 4 result is
downstream of that.  A move that changed the last bit of one of these would be
a silent re-pricing of the whole model.

So these are not "reasonable values" or a regression net taken after the fact.
They were captured by running the ORIGINAL implementation before a line was
edited, at full `repr` precision, and they are what that code returned.  An
exact `==` is the right comparison and a tolerance would defeat the purpose.

⚠️  A FAILURE HERE IS NOT A ROUNDING QUESTION.  It means either the arithmetic
moved or a `DELTA_V_REFERENCE` row underneath it moved.  `delivery.py`'s own
`_CHAIN_DV_AT_MOVE` assertion fires at import for the second case, so if that
passed and this failed, look at the arithmetic.  Either way the answer is to
tell economicspace before releasing, not to update the constant here.
"""

import json
import math
import os
import platform

import pytest

import spacecost
from spacecost import delivery


# ─────────────────────────────────────────────────────────────────────────────
# 🚨  EXACT ON THE RECORDED PLATFORM, TOLERANT EVERYWHERE ELSE
# ─────────────────────────────────────────────────────────────────────────────
# The first version of this file asserted `==` on every platform and CI went
# red on the first push, on `lunar_surface` and nothing else: Linux returned
# 21209.958393766807 where Windows returns 21209.9583937668.  One ULP.
#
# That was not a defect in the module, it was the wrong CONTRACT.  This package
# already says so in its README and enforces it in `test_parity.py`: the six
# reference tables are byte identical on every platform BECAUSE they pass
# values through, and the composite summary is promised only "the same values
# to a few ULP" BECAUSE it runs through `exp()`, which is the platform libm and
# is not required by IEEE 754 to be correctly rounded.  Every number in this
# file is a mass ratio, so every number in this file is `exp()`.
#
# ⚠️  AND `lunar_surface` FAILING ALONE IS THE TELL.  It is the only chain with
# two burns at different dry-mass fractions, so it compounds the most rounding;
# the single-burn chains happened to land on the same float.  A cross-platform
# claim that holds for six of seven cases is a claim that has not been tested,
# not a claim that is true.
#
# So the split below, which is `test_parity.py`'s own pattern rather than a new
# one: **exact on the platform the reference was recorded on, and a tolerance
# tight enough to catch any real change everywhere else.**  The smallest change
# this module could plausibly suffer is a delta-v row moving or `TUG_ISP_S`
# being derived, and the latter is the SMALLEST at 0.54% (mars_surface since
# v0.23.0; 2.96% before it); 1e-12 is nine orders of magnitude below that and
# eleven above the ULP noise.
_TOLERANCE = 1e-12


def _reference_platform():
    """The platform `reference/summary_meta.json` was recorded on."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(here, "reference", "summary_meta.json"),
              encoding="utf-8") as fh:
        return json.load(fh)["reference_platform"]


def _on_reference_platform():
    ref = _reference_platform()
    return (platform.system() == ref["system"]
            and platform.machine() == ref["machine"])


def assert_reproduces(got, want, what):
    """`==` on the recorded platform, a tight relative tolerance elsewhere.

    Not a relaxation: on the platform the numbers were captured on this is the
    exact comparison it always was, and the tolerance only ever applies where
    an exact one would be asserting something `exp()` cannot deliver.
    """
    if _on_reference_platform():
        assert got == want, (
            "%s: %r != %r on the reference platform, where this file's "
            "figures were captured.  That is a real change, not rounding."
            % (what, got, want))
    elif want == 0.0:
        assert got == 0.0, "%s: %r is not zero" % (what, got)
    else:
        rel = abs(got - want) / abs(want)
        assert rel < _TOLERANCE, (
            "%s: %r vs %r is %.3g relative, past the %g this platform is "
            "allowed for an exp()-derived value.  A libm difference is ~1e-16; "
            "anything this large is the model." % (what, got, want, rel, _TOLERANCE))


# Captured from economicspace modules/mineral_value.py @ pipeline_version
# 1.9.0, before the move.  Full precision, not rounded.
#
# ⚠️  SINCE v0.4.0 THESE ARE THE LEGACY MODEL, not the default.  They are
# reproduced by `delivered_cost_usd_per_kg(dest, LEGACY_LEO, stage_hardware=
# False)`, and that reproduction is pinned exactly: it is how every result
# economicspace measured before v0.4.0 can be re-derived rather than guessed.
LEGACY_LEO = 4253.0
DELIVERED_AT_MOVE = {
    "earth_surface": 0.0,
    "leo":           4253.0,
    "geo":           12526.338533584149,
    "cislunar":      10809.933771428967,
    "lunar_surface": 21209.9583937668,
    "mars_orbit":    13495.708351816706,
    "mars_surface":  45105.39127487685,
}

DOWNLEG_AT_MOVE = {
    "earth_surface": 0.0,
    "leo":           25409.947878851424,
    "geo":           34314.68047480949,
    "cislunar":      27316.958591940387,
    "lunar_surface": 44938.93868240678,
    "mars_orbit":    30150.150574294374,
    "mars_surface":  96394.30338160615,
}


# v0.4.0 to v0.7.0: Falcon Heavy (expendable) at the centre of its $150-159M
# band ($2,414/kg), plus the build cost of every stage the chain expends, at
# each cost row's central value.  Captured on the reference platform at full
# precision.  Since v0.8.0 an override anchor, pinned exactly, because every
# economicspace Stage 2 table priced in that span is re-derived through it.
V040_LEO = 2414.0
DELIVERED_V040 = {
    "earth_surface": 0.0,
    "leo":           2414.0,
    "geo":           8046.4842049567105,
    "cislunar":      6877.956811461624,
    "lunar_surface": 42635.25435596908,
    "mars_orbit":    8706.43063018673,
    "mars_surface":  184810.79516416567,
}


def _before_v0230(dest):
    """The arguments that put back the chain and entry rate every release
    before v0.23.0 priced with: Mars surface's terminal burn (rc-981) and the
    TPS rate on all discarded entry mass (rc-982).  No-ops elsewhere."""
    return dict(legs=delivery.DELIVERY_CHAINS_BEFORE_V0230.get(dest),
                entry_usd_per_kg=delivery.ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_AT_MOVE.items()))
def test_the_legacy_model_still_reproduces_the_source(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(
            dest, LEGACY_LEO, stage_hardware=False,
            burn_dv=delivery.CHAIN_BURN_DV_BEFORE_V090.get(dest),
            **_before_v0230(dest)),
        expected, "legacy delivered_cost_usd_per_kg(%r)" % dest)


# v0.8.0: the default.  The same model, with Falcon Heavy (expendable)'s band
# topped by NASA's $178M Europa Clipper price, centre $163M, $2,555/kg.
DELIVERED_V080 = {
    "earth_surface": 0.0,
    "leo":           2555.0,
    "geo":           8461.770763441396,
    "cislunar":      7236.339285426234,
    "lunar_surface": 43338.42955783156,
    "mars_orbit":    9153.85477258178,
    "mars_surface":  186306.17728731583,
}


# v0.9.0: the default.  v0.8.0's anchor, with the lunar descent re-pinned to
# what Apollo 15-17 flew (1,870 -> 2,050 m/s); only lunar_surface moves.
DELIVERED_V090 = dict(DELIVERED_V080, lunar_surface=48226.347276656146)
DOWNLEG_V090 = dict(DOWNLEG_AT_MOVE, lunar_surface=44742.2736509585)

# v0.11.0: the default.  A new destination, `gto`, and nothing else moves; the
# older dicts above deliberately do not carry it, because no release before
# this one priced it.
DELIVERED_V0110 = dict(DELIVERED_V090, gto=5168.322210670087)
DOWNLEG_V0110 = dict(DOWNLEG_V090, gto=24836.992875204603)

# v0.16.0: the default.  Every chain's fuel moves with hydrolox (LOX at $0.37/kg,
# rc-185), and the downleg's recovery stops being multiplied by the departure
# mass ratio (rc-254).  The dicts above reproduce through the arguments named
# in their tests.
DELIVERED_V0160 = {
    "cislunar":      7236.5414709491315,
    "earth_surface": 0.0,
    "geo":           8462.02587495172,
    "gto":           5168.435079207367,
    "leo":           2555.0,
    "lunar_surface": 48226.89646100058,
    "mars_orbit":    9154.13977497562,
    "mars_surface":  186307.0502739471,
}
# v0.21.0: the default.  LOX moves to DLA's FY2026 $0.327/kg (rc-311), so the
# tug's hydrolox fuel line moves; the downleg has no fuel line and is unchanged.
# DELIVERED_V0160 reproduces with TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210.
DELIVERED_V0210 = {
    "cislunar":      7236.490329905104,
    "earth_surface": 0.0,
    "geo":           8461.961346746166,
    "gto":           5168.406530106761,
    "leo":           2555.0,
    "lunar_surface": 48226.75754966641,
    "mars_orbit":    9154.067686134826,
    "mars_surface":  186306.82945968155,
}
# v0.23.0: the default.  Mars surface loses its separate 800 m/s terminal
# burn, because the 0.30 entry-to-rover fraction already discards the descent
# stage (rc-981), and what an entry discards is priced as TPS, structure and
# the rest at their own rows rather than all at the TPS rate (rc-982).  No
# other chain has an entry leg, so nothing else moves.  DELIVERED_V0210
# reproduces with `_before_v0230`.
DELIVERED_V0230 = dict(DELIVERED_V0210, mars_surface=140732.30109968368)
DOWNLEG_V0160 = {
    "cislunar":      27161.385343944003,
    "earth_surface": 0.0,
    "geo":           33735.00287027558,
    "gto":           24831.72057973766,
    "leo":           25369.951037708917,
    "lunar_surface": 43530.62070241556,
    "mars_orbit":    29822.868721306837,
    "mars_surface":  92052.22438878153,
}


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V040.items()))
def test_the_v040_anchor_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(
            dest, V040_LEO,
            burn_dv=delivery.CHAIN_BURN_DV_BEFORE_V090.get(dest),
            tug_fuel_usd_per_kg=delivery.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160,
            **_before_v0230(dest)),
        expected, "delivered_cost_usd_per_kg(%r, 2414.0)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V080.items()))
def test_the_v080_chain_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(
            dest, burn_dv=delivery.CHAIN_BURN_DV_BEFORE_V090.get(dest),
            tug_fuel_usd_per_kg=delivery.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160,
            **_before_v0230(dest)),
        expected, "pre-v0.9.0 delivered_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V0110.items()))
def test_the_v0110_chain_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(
            dest,
            tug_fuel_usd_per_kg=delivery.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160,
            **_before_v0230(dest)),
        expected, "pre-v0.16.0 delivered_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V0160.items()))
def test_the_v0160_chain_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(
            dest,
            tug_fuel_usd_per_kg=delivery.TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210,
            **_before_v0230(dest)),
        expected, "pre-v0.21.0 delivered_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V0210.items()))
def test_the_v0210_chain_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.delivered_cost_usd_per_kg(dest, **_before_v0230(dest)),
        expected, "pre-v0.23.0 delivered_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DELIVERED_V0230.items()))
def test_delivered_cost_is_the_v0230_model(dest, expected):
    assert_reproduces(delivery.delivered_cost_usd_per_kg(dest), expected,
                      "delivered_cost_usd_per_kg(%r)" % dest)


def test_mars_surface_has_one_edl_boundary():
    """rc-981.  The 0.30 is entry-to-rover, so nothing propulsive may follow
    the entry leg: a burn after it would charge the descent stage twice.
    8.4724 kg in LEO per kg landed, 10.6055 with the pre-v0.23.0 burn."""
    legs = delivery.DELIVERY_CHAINS["mars_surface"]
    assert legs[-1] == ("edl", delivery.MARS_LANDED_MASS_FRACTION)
    assert [l[0] for l in legs].count("edl") == 1
    assert_reproduces(delivery.delivery_mass_ratio("mars_surface"),
                      8.472398911692897, "mars_surface mass ratio")
    assert_reproduces(
        delivery.delivery_mass_ratio(
            "mars_surface",
            legs=delivery.DELIVERY_CHAINS_BEFORE_V0230["mars_surface"]),
        10.605546972696178, "pre-v0.23.0 mars_surface mass ratio")


def test_the_edl_shares_are_edlas_table_5_rounded():
    """rc-982.  The TPS and structure shares of discarded entry mass are the
    mean of the two 20 t designs in Dwyer Cianciolo et al. 2020, Table 5
    (NTRS 20200002905 p. 10), to two places; the rest takes what is left."""
    table5 = {"FR=2.25": (58_786, 12_168, 3_454),
              "FR=1.78": (54_910, 8_796, 3_634)}
    payload = 20_000
    tps = sum(t / (e - payload) for e, s, t in table5.values()) / 2
    structure = sum(s / (e - payload) for e, s, t in table5.values()) / 2
    assert round(tps, 2) == delivery.MARS_EDL_TPS_SHARE
    assert round(structure, 2) == delivery.MARS_EDL_STRUCTURE_SHARE
    assert (delivery.MARS_EDL_TPS_SHARE + delivery.MARS_EDL_STRUCTURE_SHARE
            + delivery.MARS_EDL_OTHER_SHARE) == pytest.approx(1.0, abs=1e-15)


def test_every_destination_with_a_chain_is_pinned():
    """A destination added to DELIVERY_CHAINS without a pinned price is a
    price nobody has looked at.  This is what made v0.11.0 add `gto` above."""
    assert set(delivery.DELIVERY_CHAINS) == set(DELIVERED_V0230)
    assert (set(delivery.DOWNLEG_DEPARTURE_DV_M_S) | {"earth_surface"}
            == set(DOWNLEG_V0160))


@pytest.mark.parametrize("dest,expected", sorted(DOWNLEG_AT_MOVE.items()))
def test_downleg_cost_reproduces_the_source(dest, expected):
    assert_reproduces(
        delivery.downleg_cost_usd_per_kg(
            dest, delivery.DOWNLEG_DV_BEFORE_V090.get(dest),
            recovery_in_mass_ratio=True),
        expected, "pre-v0.9.0 downleg_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DOWNLEG_V0110.items()))
def test_the_v0110_downleg_still_reproduces(dest, expected):
    assert_reproduces(
        delivery.downleg_cost_usd_per_kg(dest, recovery_in_mass_ratio=True),
        expected, "pre-v0.16.0 downleg_cost_usd_per_kg(%r)" % dest)


@pytest.mark.parametrize("dest,expected", sorted(DOWNLEG_V0160.items()))
def test_downleg_cost_is_the_v0160_model(dest, expected):
    assert_reproduces(delivery.downleg_cost_usd_per_kg(dest), expected,
                      "downleg_cost_usd_per_kg(%r)" % dest)


def test_one_recovery_is_charged_once():
    """The ground charge per kg is the same at every destination: only what is
    flown goes through the mass ratio.  Mars surface is the widest case, where
    the old charge read $5,842/kg against $1,500/kg."""
    recovery = delivery.DOWNLEG_RECOVERY_USD / delivery.DOWNLEG_BATCH_KG
    assert recovery == 1500.0
    for dest, dv in delivery.DOWNLEG_DEPARTURE_DV_M_S.items():
        r = math.exp(dv / (delivery.TUG_ISP_S * delivery.G0_M_S2))
        old = delivery.downleg_cost_usd_per_kg(dest, recovery_in_mass_ratio=True)
        # A different order of the same terms, so close rather than equal.
        assert delivery.downleg_cost_usd_per_kg(dest) == pytest.approx(
            old - recovery * (r - 1.0), rel=1e-12)
    assert round(delivery.downleg_cost_usd_per_kg("mars_surface", recovery_in_mass_ratio=True)
                 - delivery.downleg_cost_usd_per_kg("mars_surface"), 3) == 4342.079


def test_the_launch_price_comes_off_the_vehicle_table():
    """Not a literal: the whole point of the move.  The band's centre."""
    assert delivery.LEO_LAUNCH_VEHICLE == "Falcon Heavy (expendable)"
    assert delivery.LEO_LAUNCH_USD_PER_KG == 2555.0
    row = [r for r in spacecost.LAUNCH_VEHICLES_REFERENCE
           if r["name"] == delivery.LEO_LAUNCH_VEHICLE]
    assert row and float(row[0]["usd_per_kg_to_leo"]) == \
        delivery.LEO_LAUNCH_USD_PER_KG


def test_the_anchor_is_what_its_rule_selects():
    """The rule in the comment, run.  Import asserts it too; this says why.

    The two rows a reader would expect to win, and do not, are pinned out by
    name: New Glenn is cheaper on paper but its price is a rival's estimate,
    and Starship is cheaper still but does not fly.
    """
    candidates = delivery.leo_anchor_candidates()
    assert candidates[0]["name"] == delivery.LEO_LAUNCH_VEHICLE
    names = {r["name"] for r in candidates}
    assert "New Glenn" not in names
    assert "Starship (projected)" not in names
    assert "Falcon 9 (reusable)" in names
    for r in candidates:
        assert r["status"] == "operational"
        assert r["availability"] == "open"
        assert r["price_basis"] in ("published", "contract")


def test_the_hardware_rates_are_the_values_of_their_rows():
    """The central figure, the one Module 4 prices the same hardware at."""
    low = {r["category"]: float(r["value"])
           for r in spacecost.OPERATIONAL_COSTS_REFERENCE}
    assert delivery.STAGE_HARDWARE_USD_PER_KG[delivery.TUG_DRY_MASS_FRAC] == \
        low["Expendable upper stage recurring cost"]
    assert delivery.STAGE_HARDWARE_USD_PER_KG[delivery.LANDER_DRY_MASS_FRAC] == \
        low["Surface lander recurring cost"]
    # Since v0.23.0 a blend of three rows, each for its own share of what a
    # Mars entry discards (rc-982); until then the TPS row alone.
    assert delivery.ENTRY_SYSTEM_USD_PER_KG == (
        delivery.MARS_EDL_TPS_SHARE * low["Heat shield / TPS for Earth return"]
        + delivery.MARS_EDL_STRUCTURE_SHARE * low["Return capsule recurring cost"]
        + delivery.MARS_EDL_OTHER_SHARE
        * low["Expendable upper stage recurring cost"])
    assert round(delivery.ENTRY_SYSTEM_USD_PER_KG, 6) == 49_976.0


def _cheapest_open(column):
    rows = [r for r in spacecost.LAUNCH_VEHICLES_REFERENCE
            if r["status"] == "operational" and r["availability"] == "open"
            and math.isfinite(r[column])]
    return min(r[column] for r in rows)


def test_geo_is_not_dearer_than_buying_gto_directly():
    """If the chain cost more than the market's direct route, a buyer would
    take the direct route and the chain would OVERSTATE what a kilogram at GEO
    is worth -- the one error this module must not make.

    The direct route is the cheapest open GTO headline price, then the
    chain's own GTO -> GEO leg, stage built and paid for.
    """
    apogee = delivery.DELIVERY_CHAINS["geo"][-1]
    _, dv, isp, dry = apogee
    m0 = delivery.stage_mass_ratio(dv, isp, dry)
    r = math.exp(dv / (isp * delivery.G0_M_S2))
    leg_hw = ((m0 / r - 1.0) * delivery.STAGE_HARDWARE_USD_PER_KG[dry]
              + (m0 - m0 / r) * delivery.TUG_PROPELLANT_USD_PER_KG)
    direct = _cheapest_open("usd_per_kg_to_gto") * m0 + leg_hw
    assert delivery.delivered_cost_usd_per_kg("geo") <= direct


def test_gto_is_not_dearer_than_buying_gto_directly():
    """The same bound with no leg on top: a GTO kilogram priced above the
    cheapest open GTO launch would be worth more than the launch it avoids."""
    assert (delivery.delivered_cost_usd_per_kg("gto")
            <= _cheapest_open("usd_per_kg_to_gto"))


def test_gto_is_the_first_leg_of_geo():
    """The depot is on the way to GEO, so its chain is GEO's without the
    apogee burn, and a GTO kilogram can never be the dearer of the two."""
    assert delivery.DELIVERY_CHAINS["gto"] == delivery.DELIVERY_CHAINS["geo"][:1]
    assert (delivery.delivered_cost_usd_per_kg("gto")
            < delivery.delivered_cost_usd_per_kg("geo"))


def test_cislunar_is_not_dearer_than_buying_escape_directly():
    """Same argument.  A direct escape launch reaches past NRHO, so its price
    is an upper bound on what a cislunar kilogram can honestly be worth."""
    assert (delivery.delivered_cost_usd_per_kg("cislunar")
            <= _cheapest_open("usd_per_kg_to_escape"))


def test_the_downleg_cost_lines_come_off_the_operations_table():
    ops = {r["category"]: float(r["value"]) for r in spacecost.OPERATIONAL_COSTS_REFERENCE}
    assert delivery.DOWNLEG_CAPSULE_USD_PER_KG == ops["Return capsule recurring cost"]
    assert delivery.DOWNLEG_TPS_USD_PER_KG == ops["Heat shield / TPS for Earth return"]
    assert delivery.DOWNLEG_RECOVERY_USD == ops["Sample recovery operations"]


def test_every_chain_delta_v_is_a_row_of_the_delta_v_table():
    """The de-duplication, stated as a test rather than as a comment.

    Every burn in every chain must be a `DELTA_V_REFERENCE` value or the sum of
    two of them.  A literal creeping back into a chain fails here.
    """
    rows = {float(r["dv_m_per_s"]) for r in spacecost.DELTA_V_REFERENCE}
    sums = {a + b for a in rows for b in rows}
    for dest, legs in delivery.DELIVERY_CHAINS.items():
        for leg in (legs or []):
            if leg[0] != "burn":
                continue
            assert leg[1] in rows or leg[1] in sums, (
                "%s burns %s, which is neither a delta-v row nor the sum of "
                "two.  Chains derive from the table; do not type a value in."
                % (dest, leg[1]))


def test_none_and_empty_chain_are_not_the_same_thing():
    """The defect this distinction already caused once, as a test.

    `earth_surface` has NO chain and avoids no launch; `leo` has an EMPTY
    chain and avoids the whole LEO launch price.  A truthiness test reads them
    as equal and prices LEO at zero.
    """
    assert delivery.DELIVERY_CHAINS["earth_surface"] is None
    assert delivery.DELIVERY_CHAINS["leo"] == []
    assert delivery.delivered_cost_usd_per_kg("earth_surface") == 0.0
    assert delivery.delivered_cost_usd_per_kg("leo") == delivery.LEO_LAUNCH_USD_PER_KG
    assert delivery.delivery_mass_ratio("earth_surface") == 0.0
    assert delivery.delivery_mass_ratio("leo") == 1.0


def test_staging_beats_a_single_burn_to_the_lunar_surface():
    """The reason the chains are chains: 5.28 kg in LEO, not 12.81.

    A single stage burning the table's own composite "LEO -> lunar surface"
    6,100 m/s costs roughly twice the two-stage chain.  If this ever stops
    being true the leg-by-leg model has lost its argument.  (4.99 against
    10.96 on 5,920 m/s, until v0.9.0 re-pinned the descent.)
    """
    staged = delivery.delivery_mass_ratio("lunar_surface")
    composite = [r for r in spacecost.DELTA_V_REFERENCE
                 if r["segment"].endswith("lunar surface")
                 and r["segment"].startswith("LEO")]
    assert composite, "the composite LEO -> lunar surface row has gone"
    single = delivery.stage_mass_ratio(
        float(composite[0]["dv_m_per_s"]),
        delivery.TUG_ISP_S, delivery.LANDER_DRY_MASS_FRAC)
    assert round(staged, 2) == 5.28
    assert round(single, 2) == 12.81
    assert single > 2.0 * staged * 0.99


def test_the_tank_can_fail_to_close():
    """`inf` is a feasibility statement, not an expensive answer."""
    assert delivery.stage_mass_ratio(0.0, 465.0, 0.10) == 1.0
    assert delivery.stage_mass_ratio(-50.0, 465.0, 0.10) == 1.0
    assert_reproduces(delivery.stage_mass_ratio(1836.0, 465.0, 0.10),
                      1.5829357820673113, "stage_mass_ratio(1836)")
    assert_reproduces(delivery.stage_mass_ratio(4050.0, 465.0, 0.10),
                      2.8899848922428553, "stage_mass_ratio(4050)")
    assert math.isinf(delivery.stage_mass_ratio(12000.0, 465.0, 0.20))
    assert math.isinf(delivery.stage_mass_ratio(20000.0, 465.0, 0.20))


@pytest.mark.parametrize("bad", ["", "   ", "nonsense", None, "Mars"])
def test_an_unknown_destination_is_free_rather_than_fatal(bad):
    """The consumer's long-standing behaviour: no chain, no launch avoided."""
    assert delivery.delivered_cost_usd_per_kg(bad) == 0.0
    assert delivery.downleg_cost_usd_per_kg(bad) == 0.0


@pytest.mark.parametrize("dest", sorted(DELIVERED_AT_MOVE))
def test_case_and_whitespace_are_tolerated(dest):
    assert (delivery.delivered_cost_usd_per_kg("  %s  " % dest.upper())
            == delivery.delivered_cost_usd_per_kg(dest))
    assert (delivery.downleg_cost_usd_per_kg("  %s  " % dest.upper())
            == delivery.downleg_cost_usd_per_kg(dest))


def test_the_launch_price_argument_still_scales_linearly():
    """`leo_usd_per_kg` is public, so it is part of the contract.

    Linear in the launch price with the hardware term off; since v0.4.0 the
    default adds a hardware term that does not scale with it, so the default
    is launch price x mass ratio PLUS a constant, and both halves are held.
    """
    for dest in DELIVERED_AT_MOVE:
        assert delivery.delivered_cost_usd_per_kg(
            dest, 0.0, stage_hardware=False) == 0.0
        at_one = delivery.delivered_cost_usd_per_kg(
            dest, 1.0, stage_hardware=False)
        assert at_one == delivery.delivery_mass_ratio(dest)
        assert delivery.delivered_cost_usd_per_kg(dest, 0.0) == \
            delivery.delivery_hardware_usd_per_kg(dest)


def test_this_module_is_not_a_table_the_build_writes():
    """A derivation over the tables is not a table.

    If this fails somebody made `delivery` a seventh CSV.  That is allowed, but
    it restamps every output and obliges economicspace to re-run a stage that
    re-fetches live prices, so it is a deliberate release rather than a tidy-up.

    Until v0.4.0 this asserted `DATA_VERSION == "1.15.0"`, which was a proxy:
    true while nothing else moved the contract, and it failed the first time a
    table row did -- the 1.16.0 launch re-audit -- for a reason that had
    nothing to do with this module.  It now asks the question it meant: does
    the build import delivery at all.
    """
    import ast
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = open(os.path.join(here, "spacecost", "build.py"),
               encoding="utf-8").read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.ImportFrom):
            assert "delivery" not in (node.module or ""),                 "build.py imports delivery; it has become an output"
            assert "delivery" not in {a.name for a in node.names},                 "build.py imports delivery; it has become an output"


# ─────────────────────────────────────────────────────────────────────────────
# THE REGISTER: every number in this module that is TYPED rather than derived
# ─────────────────────────────────────────────────────────────────────────────
# The module's claim is that it derives its values from the reference tables.
# A claim like that decays one literal at a time, and no test of the OUTPUTS
# can see it happen: a hardcoded 3,600 and a looked-up 3,600 produce identical
# numbers and identical hashes, right up until the row moves and only one of
# them follows.
#
# So this reads the SOURCE.  Every numeric literal in delivery.py must either
# be algebra (0 and 1, the identities the rocket equation is written with) or
# carry a row here saying why it cannot come from a table.
#
# ⚠️  BOTH HALVES ARE FINDINGS.  A literal with no row is a value that stopped
# being derived; a row with no literal is a permission still being granted for
# a number somebody has since removed.  That is the same rule this package's
# consumer applies to its own `TYPED_OK` and `BORROWED` registers, and the
# reason is the same: an allowlist nobody prunes quietly stops being a
# decision and becomes a way past the check.

TYPED = {
    465.0:    "TUG_ISP_S, an upper-stage figure; the table's row is 452 s",
    452.0:    "_ISP_AT_MOVE, the table value that discrepancy is asserted against",
    0.1:      "TUG_DRY_MASS_FRAC, DOWNLEG_CAPSULE_DRY_FRAC and MARS_EDL_TPS_SHARE; "
              "no structural-fraction table",
    0.2:      "LANDER_DRY_MASS_FRAC, Apollo LM descent stage",
    0.3:      "MARS_LANDED_MASS_FRACTION, MSL 28.5% / Perseverance 30.5%",
    0.28:     "MARS_EDL_STRUCTURE_SHARE, EDLAS Phase 3 Table 5 rounded",
    50000.0:  "ENTRY_SYSTEM_USD_PER_KG_BEFORE_V0230, the TPS row's value at v0.22.0",
    0.15:     "DOWNLEG_TPS_FRAC, mirrors economicspace's heat_shield_frac_of_payload",
    10000.0:  "DOWNLEG_BATCH_KG, the batch the recovery campaign is spread over",
    120.0:    "_LEO_DEORBIT_DV_M_S; a LEO deorbit burn has no row",
    16.0:     "_GTO_DEORBIT_DV_M_S and its _DOWNLEG_DV_AT_MOVE entry; no row",
    850.0:    "_LLO_TEI_DV_M_S; TEI out of low lunar orbit has no row",
    1490.0:   "_GEO_DEORBIT_DV_M_S, a hand figure predating the 1,488 row",
    1488.0:   "_GEO_DEORBIT_ROW_AT_MOVE, the row that is asserted against",
    # The two *_AT_MOVE registers restate every derived delta-v on purpose:
    # they are what turns "a row moved" from a silent re-pricing into an
    # import error.  They are typed BECAUSE deriving them would defeat them.
    2455.0: "_CHAIN_DV_AT_MOVE", 1836.0: "_CHAIN_DV_AT_MOVE",
    3600.0: "_CHAIN_DV_AT_MOVE", 4050.0: "_CHAIN_DV_AT_MOVE",
    2050.0: "_CHAIN_DV_AT_MOVE",
    # The Mars terminal burn v0.23.0 dropped (rc-981), kept typed in
    # DELIVERY_CHAINS_BEFORE_V0230 so a pre-v0.23.0 Mars price reproduces;
    # 3,600 is that chain's TMI as well.
    800.0: "DELIVERY_CHAINS_BEFORE_V0230",
    900.0:  "_CHAIN_DV_AT_MOVE / _DOWNLEG_DV_AT_MOVE",
    450.0:  "_DOWNLEG_DV_AT_MOVE", 2700.0: "_DOWNLEG_DV_AT_MOVE",
    # What v0.9.0 replaced, kept so a pre-v0.9.0 lunar price reproduces: the
    # rows they were derived from now say 2,050 and 1,850.
    1870.0: "CHAIN_BURN_DV_BEFORE_V090", 2720.0: "DOWNLEG_DV_BEFORE_V090",
    6200.0: "_DOWNLEG_DV_AT_MOVE",
    # What the hydrolox row held before LOX moved, kept so a pre-v0.16.0 chain
    # reproduces: no table says it any more.
    1.5999999999999999: "TUG_PROPELLANT_USD_PER_KG_BEFORE_V0160",
    # And before it moved again at v0.21.0 (rc-311).
    1.7457142857142856: "TUG_PROPELLANT_USD_PER_KG_BEFORE_V0210",
}

ALGEBRA = {0, 1, 0.0, 1.0}


def _literals():
    """Every numeric literal in delivery.py, as {value: [line, ...]}."""
    import ast
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "spacecost", "delivery.py")
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    found = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant)
                and isinstance(node.value, (int, float))
                and not isinstance(node.value, bool)):
            found.setdefault(float(node.value), []).append(node.lineno)
    return found


def test_no_number_is_typed_without_a_reason():
    """A literal with no register row is a value that stopped being derived."""
    undeclared = {v: ls for v, ls in _literals().items()
                  if v not in ALGEBRA and v not in TYPED}
    assert not undeclared, (
        "delivery.py types these and the register does not explain them: "
        + "; ".join("%s at line(s) %s" % (v, ls)
                    for v, ls in sorted(undeclared.items()))
        + ".  Derive it from a reference table, or add a row to TYPED saying "
          "which table cannot supply it.")


def test_the_register_has_nothing_stale_in_it():
    """A row with no literal is a permission granted for a number that has gone."""
    present = set(_literals())
    stale = sorted(v for v in TYPED if v not in present)
    assert not stale, (
        "TYPED still allows %s, and delivery.py no longer contains them.  "
        "Drop the row: an allowlist nobody prunes stops being a decision."
        % (stale,))
