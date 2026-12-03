# -*- coding: utf-8 -*-
"""Every subcommand runs, and every exported helper is reachable from one.

The second half is the point. A helper that is exported but has no CLI path and
no README mention is a helper nobody will find, and this package exists partly
so that people who are not going to `import spacecost` can still use the
tables. `cheapest_launch_to` and `mission_cost_breakdown` were both in that
state after the extraction; the audit caught them, and this keeps them caught.
"""

import os

import pytest

import spacecost
from spacecost.cli import main


def test_show_every_table(capsys):
    for table in ("vehicles", "propellants", "deltav", "operations", "storage",
                  "environments"):
        assert main(["show", table, "-n", "3"]) == 0
        out = capsys.readouterr().out
        assert out.strip(), table + " printed nothing"


def test_propellant_ranking(capsys):
    assert main(["propellant", "6500", "-n", "5"]) == 0
    out = capsys.readouterr().out
    assert "usd_per_kg_payload_for_dv" in out


def test_launch_ranking(capsys):
    assert main(["launch", "leo", "--min-payload-kg", "5000", "-n", "3"]) == 0
    out = capsys.readouterr().out
    assert "usd_per_kg_to_leo" in out
    # The notes column is long enough to make the table unreadable; the CLI
    # trims to the columns somebody comparing vehicles actually wants.
    assert "Source:" not in out
    # Both ends of the band, not just the low one: the headline is its centre.
    assert "usd_per_kg_to_leo_low" in out and "usd_per_kg_to_leo_high" in out
    assert "price_basis" in out


def test_launch_ranking_names_its_destination_columns(capsys):
    """GTO shows GTO's payload and band, not LEO's."""
    assert main(["launch", "gto", "-n", "3"]) == 0
    out = capsys.readouterr().out
    assert "payload_gto_kg" in out and "usd_per_kg_to_gto_high" in out
    assert "payload_leo_kg" not in out


def test_launch_with_an_impossible_payload(capsys):
    """Nothing lifts 10,000 t. That is a clean 'no', not a traceback."""
    rc = main(["launch", "leo", "--min-payload-kg", "10000000"])
    assert rc == 1
    assert "no vehicle" in capsys.readouterr().out


def test_worked_example(capsys):
    assert main(["example"]) == 0
    out = capsys.readouterr().out
    for line in ("launch_usd", "outbound_prop_usd", "contingency_usd",
                 "total_usd", "launched_mass_kg"):
        assert line in out, line + " missing from the worked example"


def test_build_writes_the_seven_files(tmp_path, capsys):
    assert main(["build", "-q", "-o", str(tmp_path)]) == 0
    out_dir = os.path.join(str(tmp_path), "transportation")
    tables = sorted([
        "delta_v_segments.csv", "environments.csv", "launch_vehicles.csv",
        "operational_costs.csv", "propellants.csv", "storage_systems.csv",
        "transportation_summary.csv"])
    assert sorted(os.listdir(out_dir)) == sorted(tables
                                                 + ["build_manifest.json"])
    # The manifest names what CITATIONS.md section 9 asks a user to cite.
    import json
    import spacecost
    with open(os.path.join(out_dir, "build_manifest.json"),
              encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["package_version"] == spacecost.__version__
    assert manifest["pipeline_version"] == spacecost.DATA_VERSION
    assert manifest["files"] == tables
    assert manifest["fuel_quotes"] == {"mode": "reference"}


def test_a_snapshot_build_names_its_snapshot_in_the_manifest(tmp_path):
    """Two builds with one stamp and different fuel prices must not write the
    same manifest: a snapshot build names the snapshot and its digest
    (General_Research rc-874)."""
    import json
    from spacecost import quotes
    seed = "fuel-2026-10-17"
    assert main(["build", "-q", "-o", str(tmp_path), "--quotes", seed]) == 0
    path = os.path.join(str(tmp_path), "transportation", "build_manifest.json")
    with open(path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["fuel_quotes"] == {
        "mode": "snapshot", "snapshot": seed,
        "snapshot_sha256": quotes.snapshot_sha256(seed)}


def test_environment_reports_a_distance(capsys):
    """The derivations answer at any AU, not only at the 23 tabulated rows."""
    assert main(["environment", "2.7"]) == 0
    out = capsys.readouterr().out
    assert "solar flux" in out and "7.29" in out, out


def test_environment_rejects_a_nonsense_distance(capsys):
    assert main(["environment", "0"]) == 1
    assert "must be positive" in capsys.readouterr().out


def test_validate_runs_and_reports(capsys):
    """The gate is reachable from the command line, which is the whole point.

    `validate` was unhearable before v1.15.0: it printed through `say`, which
    is off by default. A guardrail nobody can run is not a guardrail.
    """
    assert main(["validate"]) == 0
    out = capsys.readouterr().out
    assert "finding(s)" in out
    # The committed tables are clean, so --strict must also pass. If this ever
    # fails, a committed row has drifted outside its own band.
    assert main(["validate", "--strict"]) == 0


def test_build_is_quiet_when_asked(tmp_path, capsys):
    """`-q` prints the output directory and nothing else, so it pipes."""
    main(["build", "-q", "-o", str(tmp_path)])
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1 and out[0].endswith("transportation")


@pytest.mark.parametrize("name", [
    n for n in spacecost.__all__
    if not n.startswith("_") and not n.isupper()
    and n not in {"SpacecostConfig", "say", "set_verbose",
                  "is_verbose", "validate", "build_transportation_summary"}
])
def test_public_helper_is_documented_or_reachable(name):
    """No exported helper is invisible: it is in the CLI, or in the README."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cli = open(os.path.join(here, "spacecost", "cli.py"), encoding="utf-8").read()
    readme = open(os.path.join(here, "README.md"), encoding="utf-8").read()
    assert name in cli or name in readme, (
        name + " is exported but appears in neither the CLI nor the README")

