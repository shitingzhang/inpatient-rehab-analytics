"""Build the facility cohort from four CMS files.

Link Medicare utilization records to facility information, quality measures, and
impairment counts by CMS Certification Number (CCN). Write one row per facility
to clean_facility_cohort.csv and record the cleaning checks in audit_log.csv.
"""

from collections import Counter
from pathlib import Path
import re

import numpy as np
import pandas as pd

from src._infra.input_provenance import recorded_stage

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

FILES = {
    "pac": "pac_irf_by_provider.csv",
    "general": "irf_general_information.csv",
    "qrp": "irf_provider_data.csv",
    "conditions": "irf_conditions.csv",
}

# These CMS markers are read as missing when converting values to numbers.
NO_FOOTNOTE_TOKENS = {"", "-"}   # CMS uses a dash when there is no footnote.
SUPPRESSION_TOKENS = {"*", "+", "", "NA", "N/A", "NOT AVAILABLE", "LESS THAN 11", "<11"}

SUPPRESSED_FILL = 5          # Fill value used by the historical impairment calculation.
MEASURES_KEEP = [  # QRP measure codes used downstream (see IRF_Data_Dictionary.pdf, Table 9)
    "I_017_01_PPR_PD_OBS_RATE", "I_017_01_PPR_PD_RSRR",
    "I_017_01_PPR_PD_RSRR_2_5", "I_017_01_PPR_PD_RSRR_97_5", "I_017_01_PPR_PD_VOLUME",
    "I_019_02_DTC_OBS_RATE", "I_019_02_DTC_RS_RATE", "I_019_02_DTC_VOLUME",
    "I_011_05_OBS_RATE", "I_012_06_OBS_RATE", "I_026_01_OBS_RATE",
    "I_020_01_MSPB_SCORE",
]


def clean_facilities(year=2024):
    with recorded_stage("clean"):
        run_quality_pipeline(year)


def run_quality_pipeline(year=2024):
    Path(PROCESSED_DIR).mkdir(parents=True, exist_ok=True)
    audit = Audit()
    raw = Path(RAW_DIR)

    # Read IDs as text to keep leading zeros and the original CMS missing-value codes.
    pac = pd.read_csv(raw / FILES["pac"], dtype=str, keep_default_na=False)
    general = pd.read_csv(raw / FILES["general"], dtype=str, keep_default_na=False)
    quality = pd.read_csv(raw / FILES["qrp"], dtype=str, keep_default_na=False)
    conditions = pd.read_csv(raw / FILES["conditions"], dtype=str, keep_default_na=False)

    pac = clean_pac(clean_headers(pac), audit, year)
    general = clean_headers(general)
    crosswalk = build_ccn_crosswalk(to_ccn(general["ccn"]), set(pac["ccn"]), audit)
    quality = clean_qrp(clean_headers(quality), audit, crosswalk, year)
    general = clean_general(general, audit, crosswalk)
    conditions = clean_conditions(clean_headers(conditions), audit, crosswalk)

    audit_matches(pac, general, quality, audit)

    cohort = pac.merge(general, on="ccn", how="left", validate="one_to_one")
    cohort = cohort.merge(quality, on="ccn", how="left", validate="one_to_one")
    cohort = cohort.merge(conditions, on="ccn", how="left", validate="one_to_one")
    add_review_flags(cohort, audit)

    pd.DataFrame(audit.rows).to_csv(f"{PROCESSED_DIR}/audit_log.csv", index=False)
    cohort.to_csv(f"{PROCESSED_DIR}/clean_facility_cohort.csv", index=False)
    print(f"Linked {len(cohort):,} facilities for FY {year}.")


def snake(name: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", str(name).strip().lower()).strip("_")


def to_ccn(s: pd.Series) -> pd.Series:
    """Normalize six-character CCNs and preserve letters and leading zeros."""
    t = s.astype("string").str.strip().str.upper().str.replace(r"[^0-9A-Z]", "", regex=True)
    t = t.mask(t.fillna("") == "")
    return t.str.zfill(6)


def is_suppressed(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.upper().isin(SUPPRESSION_TOKENS)


def to_num(s: pd.Series) -> pd.Series:
    cleaned = s.astype("string").str.replace(r"[,$%]", "", regex=True).str.strip()
    cleaned = cleaned.mask(is_suppressed(cleaned))
    return pd.to_numeric(cleaned, errors="coerce").astype(float)


def clean_headers(data):
    data = data.rename(columns=snake)
    return data.rename(columns={"cms_certification_number_ccn": "ccn"})


class Audit:
    def __init__(self) -> None:
        self.rows = []

    def add(self, rule_id, table, description, n, action) -> None:
        self.rows.append(
            {"rule_id": rule_id, "table": table, "check_description": description,
             "records_affected": int(n), "action_taken": action}
        )


def dominant_digits(rows):
    """Use a replacement digit only when at least 95% of unique matches agree."""
    votes = {}
    for source, target, method in rows:
        if method == "unique":
            letter, digit = source[2], target[2]
            votes.setdefault(letter, Counter())[digit] += 1

    mapping = {}
    for letter, counts in votes.items():
        digit, count = counts.most_common(1)[0]
        if count / counts.total() >= 0.95:
            mapping[letter] = digit
    return mapping


def build_ccn_crosswalk(source_ids: pd.Series, pac_ids: set, audit: Audit) -> dict:
    """Match hospital unit IDs by replacing the third character with a digit."""
    known_ids = set(source_ids.dropna())
    rows, pending = [], []
    candidates = pac_ids - known_ids
    for source_id in sorted(known_ids):
        if source_id in pac_ids or not source_id[2].isalpha():
            continue
        possible = [source_id[:2] + digit + source_id[3:] for digit in "0123456789"]
        hits = [ccn for ccn in possible if ccn in candidates]
        if len(hits) == 1:
            rows.append((source_id, hits[0], "unique"))
        elif len(hits) > 1:
            pending.append((source_id, hits))
        else:
            rows.append((source_id, None, "no_pac_counterpart"))

    dominant = dominant_digits(rows)
    for source_id, matches in pending:
        digit = dominant.get(source_id[2])
        candidate = source_id[:2] + digit + source_id[3:] if digit else None
        if candidate in matches:
            rows.append((source_id, candidate, "ambiguous_resolved"))
        else:
            rows.append((source_id, None, "ambiguous_unresolved"))

    crosswalk = pd.DataFrame(rows, columns=["source_id", "ccn", "method"])
    collision = crosswalk.ccn.notna() & crosswalk.ccn.duplicated()
    crosswalk.loc[collision, "ccn"] = None
    crosswalk.loc[collision, "method"] = "collision"
    crosswalk.to_csv(f"{PROCESSED_DIR}/ccn_crosswalk.csv", index=False)
    counts = crosswalk["method"].value_counts().to_dict()
    audit.add("DQ-09a", "crosswalk", "Unit-style CCNs (letter in position 3) in Provider Data files", len(crosswalk), "Informational")
    audit.add("DQ-09b", "crosswalk", "...mapped to exactly one PAC provider ID", counts.get("unique", 0), "Mapped")
    audit.add("DQ-09c", "crosswalk", "...ambiguous, resolved by the learned letter->digit rule", counts.get("ambiguous_resolved", 0), "Mapped")
    audit.add("DQ-09d", "crosswalk", "...ambiguous, could not be resolved", counts.get("ambiguous_unresolved", 0), "Left unmapped")
    audit.add("DQ-09e", "crosswalk", "...no PAC counterpart (e.g., closed/renumbered, too few Medicare FFS stays)",
              counts.get("no_pac_counterpart", 0), "Left unmapped")
    audit.add("DQ-09f", "crosswalk", "...would collide with an already-mapped PAC ID", collision.sum(), "Left unmapped")
    return crosswalk.dropna(subset=["ccn"]).set_index("source_id").ccn.to_dict()


def clean_pac(pac, audit, year=2024):
    expected = {"year": str(year), "year_type": "FY", "srvc_ctgry": "IRF"}
    for column, value in expected.items():
        if pac.empty or not pac[column].eq(value).fillna(False).all():
            raise ValueError(f"Expected FY {year} IRF utilization data ({column} = {value})")
    audit.add("DQ-00", "pac", "Rows loaded (all summary levels)", len(pac), "Informational")

    # Keep national and state totals in a separate reference table.
    level = pac["smry_ctgry"].str.upper()
    reference = level.isin(["NATION", "STATE"])
    audit.add("DQ-01", "pac", "National/State summary rows separated from provider rows",
              reference.sum(), "Moved out of facility table (kept for benchmarking)")
    pac_ref = pac.loc[reference]
    pac = pac.loc[~reference].copy()

    pac["ccn"] = to_ccn(pac["prvdr_id"])
    bad_ccn = ~pac["ccn"].str.fullmatch(r"[0-9A-Z]{6}", na=False)
    audit.add("DQ-02", "pac", "Provider ID is not a valid 6-character CCN", bad_ccn.sum(), "Excluded")
    pac = pac.loc[~bad_ccn]

    dup = pac.duplicated(subset=["year", "ccn"], keep="first")
    audit.add("DQ-03", "pac", "Duplicate (year, CCN) rows", dup.sum(), "Deduplicated (kept first)")
    pac = pac.loc[~dup].copy()

    pac_ref.to_csv(f"{PROCESSED_DIR}/pac_national_state_reference.csv", index=False)
    pac = clean_numeric_fields(pac, audit)
    flag_minute_mismatches(pac, audit)
    return add_stay_measures(pac, audit)


def clean_numeric_fields(pac, audit):
    # Keep the distinction between suppressed (*) and unavailable (+) percentages.
    for c, flag in [("bene_dual_pct", "dual_suppressed"), ("bene_rrl_pct", "rural_suppressed")]:
        pac[flag] = pac[c].astype("string").str.strip().eq("*")
        audit.add("DQ-04b", "pac", f"{c} suppressed ('*', true count 1-10)", pac[flag].sum(),
                  f"Flagged ({flag}); filled with 5 beneficiaries in the analysis (plan v1.3)")

    # Count marked values before converting the fields to numbers.
    prefixes = ("bene_", "tot_", "indvdl_", "cncrnt_", "cotrt_", "prmry_dx_")
    num_cols = pac.columns[pac.columns.str.startswith(prefixes)]
    n_suppressed = pac[num_cols].apply(is_suppressed).to_numpy().sum()
    pac[num_cols] = pac[num_cols].apply(to_num)
    pac = pac.copy()  # Consolidate the converted columns before adding new measures.
    audit.add("DQ-04", "pac", "Suppressed cells ('*', '+') converted to missing, across all numeric columns",
              n_suppressed, "Recorded as missing")

    pct_cols = [c for c in num_cols if c.endswith("_pct")]
    out_of_range = ((pac[pct_cols] < 0) | (pac[pct_cols] > 100)).any(axis=1)
    audit.add("DQ-05", "pac", "Any percentage column outside 0-100", out_of_range.sum(),
              "Flagged (dq_flag_pct_range); kept")
    pac["dq_flag_pct_range"] = out_of_range

    return pac


def flag_minute_mismatches(pac, audit):
    bad_minutes = pd.Series(False, index=pac.index)
    for t in ("pt", "ot", "slp"):
        parts = pac[[f"indvdl_{t}_mnts", f"cncrnt_grp_{t}_mnts", f"cotrt_{t}_mnts"]]
        total = pac[f"tot_{t}_mnts"]
        mismatch = parts.notna().all(axis=1) & total.notna() & (parts.sum(axis=1) != total)
        bad_minutes |= mismatch
    audit.add("DQ-06", "pac", "Therapy-minute components do not sum to total (PT/OT/SLP)",
              bad_minutes.sum(), "Flagged (dq_flag_minutes); kept")
    pac["dq_flag_minutes"] = bad_minutes


def add_stay_measures(pac, audit):
    bad_stay = (pac["tot_epsd_stay_cnt"] <= 0) | (pac["tot_srvc_days"] < pac["tot_epsd_stay_cnt"])
    audit.add("DQ-07", "pac", "Non-positive stays, or covered days < stays (implied LOS < 1)",
              bad_stay.fillna(False).sum(), "Excluded from LOS/efficiency metrics (set to NaN)")

    bad_pay = pac["tot_alowd_amt"] < pac["tot_mdcr_pymt_amt"]
    audit.add("DQ-08", "pac", "Allowed amount < Medicare payment (should not occur)",
              bad_pay.fillna(False).sum(), "Flagged (dq_flag_payment); kept")
    pac["dq_flag_payment"] = bad_pay.fillna(False)

    stays = pac["tot_epsd_stay_cnt"].mask(bad_stay)
    days = pac["tot_srvc_days"].mask(bad_stay)
    pac["alos_days"] = (days / stays).round(2)
    pac["medicare_pay_per_stay"] = (pac["tot_mdcr_pymt_amt"] / stays).round()
    pac["stays_per_beneficiary"] = (pac["tot_epsd_stay_cnt"] / pac["bene_dstnct_cnt"]).round(3)
    add_historical_therapy_measures(pac, days)
    pac["std_pay_per_stay"] = (pac["tot_mdcr_stdzd_pymt_amt"] / stays).round()
    pac["outlier_payment_share"] = (pac["tot_outlier_pymt_amt"] / pac["tot_mdcr_pymt_amt"]).round(4)
    return pac


def add_historical_therapy_measures(pac, days):
    """Keep the historical SQL measures. Model A uses unrounded minutes in cohort.py."""
    for t in ("pt", "ot", "slp"):
        pac[f"{t}_min_per_day"] = (pac[f"tot_{t}_mnts"] / days).round(1)
    pac["therapy_min_per_day"] = pac[["pt_min_per_day", "ot_min_per_day", "slp_min_per_day"]].sum(axis=1, min_count=3)

    total = pac[["tot_pt_mnts", "tot_ot_mnts", "tot_slp_mnts"]].sum(axis=1, min_count=3)
    total = total.where(total > 0)
    minutes = {}
    for mode in ("indvdl", "cncrnt_grp", "cotrt"):
        columns = [f"{mode}_{discipline}_mnts" for discipline in ("pt", "ot", "slp")]
        minutes[mode] = pac[columns].sum(axis=1, min_count=3)

    pac["individual_min_per_day"] = (minutes["indvdl"] / days).round(1)
    pac["group_conc_min_per_day"] = (minutes["cncrnt_grp"] / days).round(1)
    pac["cotreat_min_per_day"] = (minutes["cotrt"] / days).round(1)
    pac["individual_share"] = (minutes["indvdl"] / total).round(3)
    pac["group_therapy_share"] = (minutes["cncrnt_grp"] / total).round(3)
    pac["cotreat_share"] = (minutes["cotrt"] / total).round(3)
    for discipline in ("pt", "ot", "slp"):
        pac[f"{discipline}_share"] = (pac[f"tot_{discipline}_mnts"] / total).round(3)


def clean_qrp(qrp, audit, xwalk, year=2024):
    qrp = qrp.copy()
    qrp["ccn_source"] = to_ccn(qrp["ccn"])
    qrp["ccn"] = qrp["ccn_source"].map(xwalk).fillna(qrp["ccn_source"])
    audit.add("DQ-10", "qrp", "Long-format rows loaded (provider x measure)", len(qrp), "Informational")

    fn_codes = ["I_019_02_DTC_RS_RATE", "I_017_01_PPR_PD_RSRR"]
    for code in fn_codes:
        rows = qrp.loc[qrp["measure_code"].eq(code)]
        period = rows.start_date.eq(f"10/01/{year - 1}") & rows.end_date.eq(f"09/30/{year + 1}")
        if rows.empty or not period.fillna(False).all():
            raise ValueError(f"Expected {code} for October {year - 1} through September {year + 1}")

    duplicates = qrp.duplicated()
    qrp = qrp.loc[~duplicates].copy()
    if qrp.duplicated(["ccn", "measure_code"]).any():
        raise ValueError("Conflicting QRP records for the same CCN and measure code")
    audit.add("DQ-11", "qrp", "Identical duplicate QRP rows", duplicates.sum(), "Kept one copy")

    qrp["score_num"] = to_num(qrp["score"])
    fn = qrp["footnote"].astype("string").str.strip()
    has_fn = fn.notna() & ~fn.isin(NO_FOOTNOTE_TOKENS)
    # Keep numeric scores even when CMS attaches a footnote.
    audit.add("DQ-12", "qrp", "Rows carrying a CMS footnote", has_fn.sum(),
              "Retained the row and its footnote")
    audit.add("DQ-14", "qrp", "Numeric scores that also carry a footnote", (has_fn & qrp["score_num"].notna()).sum(),
              "Kept; check footnote meaning in IRF_Data_Dictionary.pdf")
    audit.add("DQ-15", "qrp", "Scores that are non-numeric or suppressed", qrp["score_num"].isna().sum(),
              "Set to NaN (includes comparative-performance text rows)")
    print("   QRP footnote values excluding '-' (top 8):", fn[has_fn].value_counts().head(8).to_dict())
    selected = qrp.loc[qrp["measure_code"].isin(MEASURES_KEEP)]
    periods = selected.groupby("measure_code")[["start_date", "end_date"]].agg(most_common)
    periods.to_csv(f"{PROCESSED_DIR}/irf_measure_periods.csv")

    return quality_rates(qrp, fn.where(has_fn, ""), fn_codes, audit)


def most_common(values):
    modes = values.mode()
    return modes.iloc[0] if len(modes) else ""


def quality_rates(qrp, footnotes, fn_codes, audit):
    rates = [m for m in MEASURES_KEEP if m.endswith(("OBS_RATE", "RS_RATE", "RSRR"))]
    bad = qrp["measure_code"].isin(rates) & qrp.score_num.notna() & ~qrp.score_num.between(0, 100)
    audit.add("DQ-13", "qrp", "Rate/RSRR outside 0-100", bad.sum(), "Set only the invalid score to NaN")
    qrp.loc[bad, "score_num"] = np.nan

    qrp[["ccn_source", "ccn", "measure_code", "score", "footnote", "score_num"]].to_csv(
        f"{PROCESSED_DIR}/irf_qrp_long_clean.csv", index=False)

    wide = qrp.pivot(index="ccn", columns="measure_code", values="score_num")
    wide = wide.reindex(columns=MEASURES_KEEP).rename(columns=snake)
    qrp["fn_code"] = footnotes
    notes = qrp[qrp.measure_code.isin(fn_codes)].pivot(index="ccn", columns="measure_code", values="fn_code")
    return wide.join(notes.rename(columns=snake).add_suffix("_fn")).reset_index()


def clean_general(gen, audit, xwalk):
    gen["ccn_source"] = to_ccn(gen.ccn)
    gen["ccn"] = gen.ccn_source.map(xwalk).fillna(gen.ccn_source)
    gen["is_unit_ccn"] = gen.ccn_source.str[2].str.isalpha().fillna(False)
    duplicate = gen.ccn.duplicated()
    audit.add("DQ-20", "general", "Duplicate CCN rows (after unit-ID mapping)", duplicate.sum(), "Deduplicated (kept first)")
    cols = ["ccn", "ccn_source", "is_unit_ccn", "provider_name", "state",
            "cms_region", "ownership_type", "certification_date"]
    return gen.loc[~duplicate, cols].rename(columns={"provider_name": "general_name", "state": "general_state"})


def clean_conditions(cond, audit, xwalk):
    """Prepare impairment counts for the historical analysis.

    The historical rule assigns the same fill value to suppressed and unavailable
    counts. The audit counts these rows before deduplication. The current analysis
    distinguishes these cases in cohort.py.
    """
    cond["ccn_source"] = to_ccn(cond.ccn)
    cond["ccn"] = cond["ccn_source"].map(xwalk).fillna(cond["ccn_source"])
    cond["suppressed"] = is_suppressed(cond["count"])
    cond["n_filled"] = to_num(cond["count"]).where(~cond["suppressed"], SUPPRESSED_FILL)
    audit.add("DQ-21", "conditions", "Legacy fill-eligible condition rows (all tokens; before deduplication)", cond["suppressed"].sum(),
              f"Historical reproduction: filled with {SUPPRESSED_FILL}, including Not Available (not a known small count); legacy per-provider count is dx_n_suppressed_cells")
    n_supp = cond.groupby("ccn")["suppressed"].sum()
    audit.add("DQ-22", "conditions", "Condition providers with >=3 legacy fill-eligible rows (before deduplication; not restricted to PAC)",
              (n_supp >= 3).sum(), "Historical rule includes Not Available; legacy sensitivity restricts to <=1 legacy fill-eligible row, not the current true-suppression count")
    dup = cond.duplicated(subset=["ccn", "condition"], keep="first")
    audit.add("DQ-23", "conditions", "Duplicate (CCN, condition) rows", dup.sum(), "Deduplicated (kept first)")
    cond = cond.loc[~dup]

    counts = cond.pivot(index="ccn", columns="condition", values="n_filled").rename(columns=snake)
    total = counts.sum(axis=1, min_count=1)
    shares = (100 * counts).div(total, axis=0).round(1)
    flags = cond.pivot(index="ccn", columns="condition", values="suppressed").rename(columns=snake)
    wide = counts.add_prefix("dx_n_")
    wide["dx_n_total"] = total
    wide = wide.join(shares.add_prefix("dx_pct_"))
    wide["dx_n_suppressed_cells"] = n_supp.astype(float)
    return wide.join(flags.astype(float).add_prefix("dx_supp_")).reset_index()


def audit_matches(pac, gen, qrp, audit):
    audit.add("DQ-30", "join", "PAC providers with no match in General Information",
              (~pac["ccn"].isin(gen["ccn"])).sum(), "Kept (left join); ownership/region = NaN")
    audit.add("DQ-31", "join", "PAC providers with no QRP measures (e.g., not required / too small)",
              (~pac["ccn"].isin(qrp["ccn"])).sum(), "Kept; outcome columns = NaN")
    audit.add("DQ-32", "join", "QRP facilities absent from PAC file (non-FFS-Medicare volume, new, or suppressed)",
              (~qrp["ccn"].isin(pac["ccn"])).sum(), "Not in analytical cohort")


def add_review_flags(cohort, audit):
    # Compare length of stay with the median for the facility's ownership group.
    peer = cohort.groupby("ownership_type")["alos_days"]
    cohort["alos_vs_peer_median"] = (cohort["alos_days"] / peer.transform("median")).round(3)
    discharge = cohort["i_019_02_dtc_rs_rate"]
    low_dtc = discharge < discharge.quantile(0.25)
    cohort["review_flag"] = np.select(
        [discharge.isna() | cohort["alos_days"].isna(),
         (cohort["alos_vs_peer_median"] >= 1.2) & low_dtc],
        ["Incomplete Data", "Priority for Review"],
        default="Standard",
    )
    audit.add("DQ-40", "cohort", "Facilities flagged 'Incomplete Data' (missing DTC or ALOS)",
              (cohort["review_flag"] == "Incomplete Data").sum(), "Retained; excluded from outcome comparisons")
