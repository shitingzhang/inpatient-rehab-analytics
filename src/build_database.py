"""Load the cleaned CSVs into a new SQLite file using sql/schema.sql."""

from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from src._infra.input_provenance import DB, SCHEMA, recorded_stage, require_closed_database

DATA = Path(DB).parent
FLAGS = ["is_unit_ccn", "dual_suppressed", "rural_suppressed",
         "dq_flag_pct_range", "dq_flag_minutes", "dq_flag_payment"]
IDS = {"ccn": str, "ccn_source": str, "source_id": str}


def parse_flag(value):
    values = {"true": 1, "1": 1, "1.0": 1, "false": 0, "0": 0, "0.0": 0, "": np.nan}
    return values[value.strip().lower()]


def load_reference():
    """Keep the original CMS values next to the numeric benchmarks."""
    raw = pd.read_csv(DATA / "pac_national_state_reference.csv", dtype=str, keep_default_na=False)
    text = ["year_type", "smry_ctgry", "srvc_ctgry", "prvdr_id", "prvdr_name",
            "prvdr_city", "state", "prvdr_zip"]
    numbers = raw.drop(columns=text)
    table = raw.copy()
    for col in numbers:
        tokens = raw[col].str.strip().replace(["", "*", "+"], pd.NA)
        values = pd.to_numeric(tokens, errors="raise")
        if not np.isfinite(values.dropna()).all():
            raise ValueError(f"Invalid benchmark in {col}")
        table[col] = values.astype("Int64" if col == "year" else "float64")
    return table.join(numbers.add_suffix("_raw"))


def load_tables(conn):
    types = {**IDS, "i_019_02_dtc_rs_rate_fn": str, "i_017_01_ppr_pd_rsrr_fn": str}
    wide = pd.read_csv(DATA / "clean_facility_cohort.csv", dtype=types,
                       converters={flag: parse_flag for flag in FLAGS})
    wide = wide.replace([np.inf, -np.inf], np.nan)

    conn.executescript(Path(SCHEMA).read_text(encoding="utf-8"))
    columns = [row[1] for row in conn.execute("PRAGMA table_info(facility)")]
    tables = {
        "facility": wide[columns],
        "facility_wide": wide,
        "qrp_long": pd.read_csv(DATA / "irf_qrp_long_clean.csv", dtype=IDS),
        "ccn_crosswalk": pd.read_csv(DATA / "ccn_crosswalk.csv", dtype=IDS),
        "pac_reference": load_reference(),
        "measure_periods": pd.read_csv(DATA / "irf_measure_periods.csv"),
        "audit_log": pd.read_csv(DATA / "audit_log.csv"),
    }
    for name, frame in tables.items():
        frame.to_sql(name, conn, if_exists="append", index=False)
        print(name, len(frame))
    conn.execute("CREATE INDEX idx_qrp_ccn_measure ON qrp_long(ccn, measure_code)")
    conn.commit()
    if conn.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity check failed")


def build_database():
    # A failed import leaves the previous database intact.
    with recorded_stage("database") as check_sources, TemporaryDirectory(dir=DATA, prefix=".db-build-") as tmp:
        require_closed_database(Path(DB))
        staged = Path(tmp) / "irf.db"
        with closing(sqlite3.connect(staged)) as conn:
            load_tables(conn)
        check_sources()
        require_closed_database(Path(DB))
        staged.replace(DB)
