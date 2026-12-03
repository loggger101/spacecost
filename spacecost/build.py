# -*- coding: utf-8 -*-
"""The pipeline: load the tables, fold in live prices, validate, write CSVs.

Extracted verbatim from economicspace modules/transportation.py, pipeline_version 1.14.0,
commit b0b18b2de301653ee23de1bd3779867ae5b617a1 (2026-09-04).
"""

import json
import os
from datetime import datetime
from typing import Dict, Optional

import pandas as pd

from ._log import say
from .config import CONFIG, SpacecostConfig
from .prices import (fetch_yfinance_fuel_prices, merge_propellant_prices,
                     snapshot_fuel_prices)
from .quotes import load_snapshot, recorded_date, snapshot_sha256
from .tables import (build_transportation_summary, load_delta_v,
                     load_environments, load_launch_vehicles,
                     load_operational_costs, load_propellants, load_storage)
from .validate import validate

# MAIN PIPELINE
# ─────────────────────────────────────────────────────────────────────────────
def build_catalog(
    config:       SpacecostConfig = CONFIG,
    catalog_date: Optional[str]   = None,
) -> Dict[str, pd.DataFrame]:
    """
    Build every reference table and write the seven CSVs.

    `catalog_date` pins the `catalog_date` stamp, "YYYY-MM-DD", instead of
    taking today. Pass it when you are comparing two builds: the stamp is a
    PROVENANCE column, not a model value, and midnight falling between two
    runs otherwise reads exactly like a defect. That mistake cost the parent
    project a release once -- it dropped `pipeline_version` before hashing
    and not this, got a clean MATCH on two cells and a DIFFER on the other
    two, and the whole difference was the date.

    Returns a dict of frames:
        {
          "launch_vehicles":   DataFrame,
          "propellants":       DataFrame,
          "delta_v_segments":  DataFrame,
          "operational_costs": DataFrame,
          "storage_systems":   DataFrame,
          "environments":      DataFrame,  # v1.15.0
          "summary":           DataFrame,  # vehicle × segment × propellant
        }

    validate() runs here and its findings are DISCARDED, deliberately: a build
    must not die because a speculative row sits outside a sanity band.  If you
    want the findings, call `validate(...)` yourself, or run `spacecost
    validate --strict`, which is what CI gates on.
    """
    t0 = datetime.now()

    say("=" * 75)
    say("     SPACECOST - TRANSPORTATION COST TABLES")
    say(f"      {t0.strftime('%Y-%m-%d %H:%M:%S')}  |  v{config.pipeline_version}")
    say("=" * 75)

    # ── Step 1, Reference tables (always-on) ────────────────────────────────
    launch_df = load_launch_vehicles()
    prop_ref  = load_propellants()
    dv_df     = load_delta_v()
    ops_df    = load_operational_costs()
    store_df  = load_storage()
    env_df    = load_environments()

    # ── Step 2, Commodity proxies, live or recorded ─────────────────────────
    if config.use_yfinance and config.quote_snapshot:
        raise ValueError(
            "use_yfinance and quote_snapshot are both set: choose live quotes "
            "or the recorded snapshot %r, not both" % config.quote_snapshot)
    if config.use_yfinance:
        live_prop = fetch_yfinance_fuel_prices(config)
    elif config.quote_snapshot:
        live_prop = snapshot_fuel_prices(config)
        # A recorded build carries the day its quotes were recorded, so two
        # builds from one snapshot are the same bytes whatever day they run.
        catalog_date = catalog_date or recorded_date(
            load_snapshot(config.quote_snapshot))
    else:
        live_prop = pd.DataFrame()

    # ── Step 3, Merge live into propellant reference ────────────────────────
    prop_df = merge_propellant_prices(prop_ref, live_prop)

    # ── Step 4: Validation ──────────────────────────────────────────────────
    validate(launch_df, prop_df, dv_df, ops_df, env_df, store_df,
             config=config)

    # ── Step 5: Composite summary ───────────────────────────────────────────
    summary_df = build_transportation_summary(launch_df, prop_df, dv_df, config)

    # ── Step 6, Metadata + export ───────────────────────────────────────────
    out_dir = config.table_dir()
    os.makedirs(out_dir, exist_ok=True)
    stamp   = catalog_date or t0.strftime("%Y-%m-%d")
    for df in (launch_df, prop_df, dv_df, ops_df, store_df, env_df,
               summary_df):
        df["catalog_date"]     = stamp
        df["pipeline_version"] = config.pipeline_version

    files = {
        "launch_vehicles.csv":          launch_df,
        "propellants.csv":              prop_df,
        "delta_v_segments.csv":         dv_df,
        "operational_costs.csv":        ops_df,
        "storage_systems.csv":          store_df,
        "environments.csv":             env_df,
        "transportation_summary.csv":   summary_df,
    }
    for fname, df in files.items():
        path = os.path.join(out_dir, fname)
        # lineterminator is pinned because pandas defaults it to os.linesep,
        # which makes a catalog written on Linux differ from the same catalog
        # written on Windows in every line, for no model reason.  CRLF is the
        # existing Windows output, so pinning it changes nothing here.
        df.to_csv(path, index=False, lineterminator="\r\n")
        say(f"       {fname:32s} -> {path}  ({len(df):,} rows)")

    # WHAT TO CITE, TRAVELLING WITH THE TABLES.  CITATIONS.md section 9 asks
    # for the package release beside the data contract, and the CSVs carry
    # only the contract: a package release can leave it unmoved
    # (General_Research rc-773).  Values are untouched; this file only names
    # the build.
    from . import __version__
    # HOW THE FUELS WERE PRICED.  Two builds with one stamp, one on reference
    # prices and one on a snapshot, wrote byte-identical manifests beside
    # different propellants.csv files until 0.22.0 (General_Research rc-874).
    # A snapshot build names the snapshot and its checked digest; a live
    # build's per-row quote dates are in propellants.csv itself.
    if config.use_yfinance:
        fuel_quotes = {"mode": "live"}
    elif config.quote_snapshot:
        fuel_quotes = {"mode": "snapshot",
                       "snapshot": config.quote_snapshot,
                       "snapshot_sha256": snapshot_sha256(config.quote_snapshot)}
    else:
        fuel_quotes = {"mode": "reference"}
    manifest = {"package_version": __version__,
                "pipeline_version": config.pipeline_version,
                "catalog_date": stamp,
                "fuel_quotes": fuel_quotes,
                "files": sorted(files)}
    with open(os.path.join(out_dir, "build_manifest.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    elapsed = (datetime.now() - t0).total_seconds()
    say("\n" + "=" * 75)
    say("  OK  TRANSPORTATION CATALOG COMPLETE")
    say(f"      Tables   : {len(files)}")
    say(f"      Elapsed  : {elapsed:.1f}s")
    say("=" * 75)

    return {
        "launch_vehicles":   launch_df,
        "propellants":       prop_df,
        "delta_v_segments":  dv_df,
        "operational_costs": ops_df,
        "storage_systems":   store_df,
        "environments":      env_df,
        "summary":           summary_df,
    }

