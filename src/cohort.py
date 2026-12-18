"""Construct therapy shares from reported minutes and impairment shares from CMS counts."""

from contextlib import closing
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

from src.utils import DB, OUTPUT
from src.clean_data import snake

MODEL_A = "A_complete_composition"
MODEL_B = "B_no_composition_all"
MODEL_C = "C_no_composition_same_sample"

EXPOSURES = ["group10", "cotreat5", "pt5", "slp5"]
IMPAIRMENT_GROUPS = [
    "all_other_conditions",
    "brain_disease_or_condition_non_traumatic",
    "brain_injury_traumatic",
    "hip_or_femur_fracture",
    "hip_or_knee_replacement_amputation_or_other_bone_or_joint_condition",
    "nervous_system_disorder_excluding_stroke",
    "spinal_cord_disease_or_condition_non_traumatic",
    "spinal_cord_injury_traumatic",
    "stroke",
]
ADJUST = [
    "for_profit", "government", "physician", "unit", "risk", "age",
    "dual10", "rural10", "dual_suppressed", "rural_suppressed", "log_stays",
]
OUTCOMES = {
    "DTC": "i_019_02_dtc_rs_rate",
    "RSRR": "i_017_01_ppr_pd_rsrr",
    "PAY": "std_pay_k",
}


SPINAL = ["spinal_cord_disease_or_condition_non_traumatic", "spinal_cord_injury_traumatic"]
REF_GROUP = "all_other_conditions"


def load_facility(db_path):
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        return pd.read_sql_query("SELECT * FROM facility", conn)


def prepare(data):
    """Build the adjustment variables and express payments in thousands of dollars."""
    facilities = data.copy()
    facilities["risk"] = facilities.bene_avg_risk_scre
    facilities["age"] = facilities.bene_avg_age
    facilities["log_stays"] = np.log(facilities.tot_epsd_stay_cnt.where(facilities.tot_epsd_stay_cnt > 0))
    facilities["unit"] = facilities.is_unit_ccn.astype(float)
    facilities["std_pay_k"] = facilities.std_pay_per_stay / 1000

    # Only a suppressed count gets the working value of five beneficiaries.
    for name, col in [("dual", "bene_dual_pct"), ("rural", "bene_rrl_pct")]:
        flag = name + "_suppressed"
        facilities[flag] = facilities[flag].astype(float)
        pct = facilities[col].mask(facilities[flag].eq(1), 100 * 5 / facilities.bene_dstnct_cnt)
        facilities[name + "10"] = pct / 10

    ownership = facilities.ownership_type.str.strip().str.lower()
    known = ownership.isin(["for profit", "non-profit", "government", "physician"])
    for category in ["for profit", "government", "physician"]:
        facilities[category.replace(" ", "_")] = ownership.eq(category).astype(float).where(known)
    return facilities


def imp_terms(data):
    return sorted(col for col in data if col.startswith("imp10_"))


def clean_counts(raw, fill):
    """CMS footnotes distinguish suppressed counts from unavailable counts."""
    conditions = raw.copy()
    conditions["ccn"] = conditions["CMS Certification Number (CCN)"].astype("string").str.strip()
    if not conditions.ccn.str.fullmatch(r"[0-9A-Z]{6}").fillna(False).all():
        raise ValueError("Invalid condition CCN")
    conditions["group"] = conditions.Condition.map(snake)
    if conditions.duplicated(["ccn", "group"]).any():
        raise ValueError("Duplicate condition key")
    token = conditions.Count.astype("string").str.strip().str.upper()
    footnote = conditions.Footnote.astype("string").str.strip()
    small = token.eq("LESS THAN 11") & footnote.eq("1")
    unknown = token.eq("NOT AVAILABLE") & footnote.eq("2")
    numeric = token.str.fullmatch(r"[0-9]+") & footnote.eq("-")
    if not (small | unknown | numeric).fillna(False).all():
        raise ValueError("Unknown count token or contradictory footnote")
    conditions["filled_count"] = pd.to_numeric(token.mask(unknown).mask(small, str(fill)))
    conditions["small"] = small.astype(int)
    conditions["unknown"] = unknown.astype(int)
    return conditions


def condition_tables(raw, expected_groups, fill=5):
    conditions = clean_counts(raw, fill)
    counts = conditions.pivot(index="ccn", columns="group", values="filled_count")
    flags = conditions.pivot(index="ccn", columns="group", values="small")
    counts = counts.reindex(columns=expected_groups)
    flags = flags.reindex(columns=expected_groups)
    total = counts.sum(axis=1, min_count=len(expected_groups))
    strict_total = total.where(total > 0)
    pct = 100 * counts.div(strict_total, axis=0)
    merged = counts.copy()
    if all(g in merged for g in SPINAL):
        merged["spinal_cord_any"] = merged[SPINAL].sum(axis=1, min_count=2)
        merged = merged.drop(columns=SPINAL)
    model_pct = 100 * merged.div(strict_total, axis=0)
    return {
        "counts": counts,
        "flags": flags,
        "pct": pct,
        "model_pct": model_pct,
        "total": strict_total,
        "small_cells": conditions.groupby("ccn").small.sum(),
        "unavailable_cells": conditions.groupby("ccn").unknown.sum(),
        "audit": {
            "condition_rows": len(conditions),
            "true_suppressed_cells": int(conditions["small"].sum()),
            "unavailable_cells": int(conditions["unknown"].sum()),
        },
    }


def clean_minutes(raw):
    """Keep provider rows and verify each discipline's total before computing shares."""
    providers = raw.loc[raw.SMRY_CTGRY.eq("PROVIDER")].copy()
    providers["PRVDR_ID"] = providers.PRVDR_ID.str.strip()
    minutes = providers.set_index("PRVDR_ID")
    disciplines = ["PT", "OT", "SLP"]
    modes = ["TOT", "INDVDL", "CNCRNT_GRP", "COTRT"]
    columns = [f"{mode}_{discipline}_MNTS" for mode in modes for discipline in disciplines]
    tokens = minutes[columns].astype("string").apply(lambda col: col.str.strip())
    values = tokens.replace("*", pd.NA).apply(pd.to_numeric, errors="raise")
    if (values.isna() & tokens.ne("*").fillna(True)).any(axis=None):
        raise ValueError("Unexpected missing minute token")
    if values.lt(0).any(axis=None) or np.isinf(values.to_numpy(float)).any():
        raise ValueError("Invalid therapy minutes")
    for discipline in disciplines:
        parts = [f"{mode}_{discipline}_MNTS" for mode in modes[1:]]
        reported = values[f"TOT_{discipline}_MNTS"]
        components = values[parts].sum(axis=1, min_count=3)
        if (reported.notna() & components.notna() & reported.ne(components)).any():
            raise ValueError("Minute components do not sum to total")
    return values


def minute_exposures(raw):
    return shares_from_minutes(clean_minutes(raw))


def total_minutes(minutes):
    return minutes[["TOT_PT_MNTS", "TOT_OT_MNTS", "TOT_SLP_MNTS"]].sum(axis=1, min_count=3)


def shares_from_minutes(minutes):
    """Use a common denominator across physical, occupational and speech therapy."""
    total = total_minutes(minutes)
    total = total.where(total > 0)
    group = minutes[["CNCRNT_GRP_PT_MNTS", "CNCRNT_GRP_OT_MNTS", "CNCRNT_GRP_SLP_MNTS"]]
    cotreatment = minutes[["COTRT_PT_MNTS", "COTRT_OT_MNTS", "COTRT_SLP_MNTS"]]

    # One model unit represents 10 percentage points for group therapy and 5 for the other shares.
    shares = pd.DataFrame(index=minutes.index)
    shares["group10"] = group.sum(axis=1, min_count=3) / total * 10
    shares["cotreat5"] = cotreatment.sum(axis=1, min_count=3) / total * 20
    shares["pt5"] = minutes["TOT_PT_MNTS"] / total * 20
    shares["slp5"] = minutes["TOT_SLP_MNTS"] / total * 20
    return shares


def check_groups(observed, source):
    missing = set(IMPAIRMENT_GROUPS) - set(observed)
    extra = set(observed) - set(IMPAIRMENT_GROUPS)
    if missing or extra:
        raise ValueError(f"{source} impairment groups differ: missing {sorted(missing)}, extra {sorted(extra)}")


def add_impairment_shares(facilities, tables):
    # The SQL table also serves the historical queries. Replace its rounded
    # impairment percentages with the counts based on the original footnotes.
    historical = facilities.filter(regex="^dx_").columns
    facilities = facilities.drop(columns=historical).set_index("ccn")
    facilities = facilities.join(tables["counts"].add_prefix("dx_n_"))
    facilities = facilities.join(tables["pct"].add_prefix("dx_pct_"))
    facilities = facilities.join(tables["flags"].add_prefix("dx_supp_"))
    facilities["dx_n_total"] = tables["total"]
    facilities["dx_n_suppressed_cells"] = tables["small_cells"]
    facilities["dx_n_unavailable_cells"] = tables["unavailable_cells"]
    facilities["condition_record_missing"] = ~facilities.index.isin(tables["counts"].index)
    facilities["composition_unknown"] = facilities.dx_n_total.isna()
    shares = tables["model_pct"].drop(columns=REF_GROUP) / 10
    facilities = facilities.join(shares.add_prefix("imp10_"))
    return facilities


def construct(root=Path("."), *, small_count=5):
    """Join the reported minutes and impairment counts to the linked facility records."""
    root = Path(root).resolve()
    facilities = load_facility(root / DB)
    groups = facilities.filter(regex="^dx_pct_").columns.str.removeprefix("dx_pct_")
    check_groups(groups, "Database")
    facilities = prepare(facilities)
    raw = pd.read_csv(root / "data/raw/irf_conditions.csv", dtype=str, keep_default_na=False)
    crosswalk = pd.read_csv(root / "data/processed/ccn_crosswalk.csv", dtype=str, keep_default_na=False)
    crosswalk = crosswalk[crosswalk.ccn.ne("")]
    if not crosswalk.source_id.is_unique or not crosswalk.ccn.is_unique:
        raise ValueError("Ambiguous crosswalk")
    mapping = crosswalk.set_index("source_id").ccn
    key = "CMS Certification Number (CCN)"
    raw[key] = raw[key].map(mapping).fillna(raw[key])
    check_groups(raw.Condition.map(snake).unique(), "CMS Conditions")
    tables = condition_tables(raw, IMPAIRMENT_GROUPS, fill=small_count)
    facilities = add_impairment_shares(facilities, tables)

    pac = pd.read_csv(root / "data/raw/pac_irf_by_provider.csv", dtype=str, keep_default_na=False)
    shares = minute_exposures(pac)
    facilities = facilities.join(shares, validate="one_to_one").reset_index()
    audit = tables["audit"]
    audit.update(
        provider_count=len(facilities),
        providers_without_condition_record=int(facilities.condition_record_missing.sum()),
        providers_with_Not_Available=int(facilities.dx_n_unavailable_cells.gt(0).sum()),
        composition_unknown_total=int(facilities.composition_unknown.sum()),
    )
    return facilities, audit


def load_inputs(results_dir=OUTPUT):
    if not (results_dir / "primary_12.csv").exists():
        raise FileNotFoundError("Run python run.py first")
    cohort = pd.read_csv(results_dir / "cohort_private.csv", dtype={"ccn": str}, index_col="ccn")
    members = pd.read_csv(results_dir / "model_membership_private.csv", dtype={"ccn": str})
    primary = pd.read_csv(results_dir / "primary_12.csv", index_col=["outcome", "term"])
    if cohort.index.hasnans or not cohort.index.is_unique:
        raise ValueError("Each cohort row needs a unique facility identifier")
    if not primary.index.is_unique:
        raise ValueError("Duplicate outcome and term in the primary estimates")
    return cohort, members, primary


def load_outcome_sample(cohort, members, model, outcome):
    ids = members.loc[(members.model == model) & (members.outcome == outcome), "ccn"]
    if ids.empty or not ids.is_unique or not ids.isin(cohort.index).all():
        raise ValueError(f"Invalid facility membership for {model}, {outcome}")
    return cohort.loc[ids]


def model_a_sample(cohort, members, outcome, terms):
    """Require exactly the original complete cases before comparing another fit."""
    sample = load_outcome_sample(cohort, members, MODEL_A, outcome)
    eligible = cohort.dropna(subset=[OUTCOMES[outcome], "state", *terms])
    if set(sample.index) != set(eligible.index):
        raise ValueError(f"Model A membership changed for {outcome}")
    return sample


def shared_model_a(cohort, members, terms):
    """Use one sample only if all three outcomes have the same complete cases."""
    discharge = model_a_sample(cohort, members, "DTC", terms)
    for outcome in ("RSRR", "PAY"):
        sample = model_a_sample(cohort, members, outcome, terms)
        if set(sample.index) != set(discharge.index):
            raise ValueError(f"Model A membership differs for {outcome} and discharge")
    return discharge
