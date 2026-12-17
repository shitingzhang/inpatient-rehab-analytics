"""Refit the FY 2024 Model A sample after restricting certification history."""
import json
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

from src._infra.model_publication import digest
from src._infra.results import followup, load_inputs, shared_model_a
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import adjusted_pvalues, fit
from src.supplementary.period_check import ARCHIVE, EXPECTED
from src.supplementary.volume_history import GENERAL, MID, annual, certification

FILES = ["certification_refits.csv", "certification_dates.csv", "certification_changes.csv"]
STATS = ["coef", "se", "ci_low", "ci_high", "p"]


def restrictions(old, current, observed23):
    """An earlier directory entry establishes prior certification even after a date revision."""
    if not (old.index.equals(current.index) and observed23.index.equals(current.index)):
        raise ValueError("Certification and utilization keys do not match")
    if current.isna().any() or observed23.isna().any():
        raise ValueError("Missing current certification or utilization indicator")
    earliest = pd.concat([old, current], axis=1).min(axis=1)
    return {
        "full": current.notna(),
        "before_fy24": earliest.lt("2023-10-01"),
        "exclude_fy24_only": ~earliest.between("2023-10-01", "2024-09-30"),
        "before_fy23": earliest.lt("2022-10-01"),
        "before_fy22": earliest.lt("2021-10-01"),
        "confirmed_before_fy22": old.eq(current) & current.lt("2021-10-01"),
        "current_before_fy24": current.lt("2023-10-01"),
        "exclude_archive_fy22": ~old.between("2021-10-01", "2022-09-30"),
        "observed_fy23": observed23,
    }


def date_band(dates):
    return pd.cut(dates, pd.to_datetime(["1900-01-01", "2021-10-01", "2022-10-01", "2023-10-01",
                                         "2024-10-01", "2100-01-01"]), right=False,
                  labels=["before_fy22", "fy22", "fy23", "fy24", "after_fy24"]).astype("string").fillna("missing")


def histories(s, batch):
    audit = json.loads((batch / "data_audit.json").read_text(encoding="utf8"))
    if digest(GENERAL) != audit["source_sha256"][GENERAL.as_posix()] or digest(ARCHIVE) != EXPECTED[ARCHIVE]:
        raise ValueError("Unexpected CMS directory files")
    if s.ccn_source.isna().any() or not s.ccn_source.is_unique:
        raise ValueError("Expected one source number per facility")
    with ZipFile(ARCHIVE) as archive:
        with archive.open("Inpatient_Rehabilitation_Facility-General_Information_Sep2024.csv") as f:
            old = s.ccn_source.map(certification(f))
    current = s.ccn_source.map(certification(GENERAL))
    prev = annual(MID, 2023, "0524e65fab86026b1eac2110f7f5d9be2b8d82ae9c86c24a0217222d1185e421").reindex(s.index)
    observed = prev.state.eq(s.state).fillna(False) & prev.stays.gt(0)
    dates = pd.DataFrame(dict(archive=date_band(old), current=date_band(current), same_date=old.eq(current),
                              hospital_units=s.unit.astype(int), observed_fy23=observed.astype(int)))
    counts = dates.groupby(["archive", "current", "same_date"], as_index=False).agg(
        n=("hospital_units", "size"), hospital_units=("hospital_units", "sum"), observed_fy23=("observed_fy23", "sum")
    )
    return restrictions(old, current, observed), counts


def refit(s, terms, label):
    rows = []
    for outcome, y in OUTCOMES.items():
        table = fit(s, y, terms)
        rows.append(table.loc[EXPOSURES, STATS].assign(outcome=outcome, clusters=s.state.nunique()))
    result = pd.concat(rows).reset_index()
    result["q_within_12"] = adjusted_pvalues(result.p, "fdr_bh")
    return result.assign(sample=label, n=len(s), hospital_units=int(s.unit.sum()))


def deleted_slopes(s, terms, states):
    """Demean within states once. Omitting a whole state preserves all other means."""
    data = s[terms + [OUTCOMES["DTC"], OUTCOMES["RSRR"]]]
    centered = (data - data.groupby(s.state).transform("mean")).to_numpy(float)
    slopes = []
    for state in states:
        d = centered[s.state.ne(state)]
        beta, _, rank, _ = np.linalg.lstsq(d[:, :-2], d[:, -2:], rcond=None)
        if rank != len(terms):
            raise ValueError(f"Rank loss after removing {state}")
        slopes.append(beta[terms.index("group10")])
    return np.array(slopes)


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    sample = shared_model_a(cohort, members, terms)
    samples, counts = histories(sample, batch)
    results = pd.concat([refit(sample.loc[keep], terms, label) for label, keep in samples.items()])
    full = results.loc[results["sample"].eq("full")].set_index(["outcome", "term"])
    cols = ["n", "clusters", *STATS, "q_within_12"]
    ref = primary.rename(columns={"q_bh_primary_12": "q_within_12"})
    np.testing.assert_allclose(full.loc[ref.index, cols], ref[cols], atol=1e-8, rtol=0)

    # Pair the deletions because the full and restricted samples overlap.
    states = sorted(sample.state.unique())
    g = len(states)
    base = deleted_slopes(sample, terms, states)
    estimates = results.loc[results.term.eq("group10")].pivot(index="sample", columns="outcome", values="coef")
    changes = []
    for label in ["before_fy24", "before_fy22", "confirmed_before_fy22"]:
        diff = deleted_slopes(sample.loc[samples[label]], terms, states) - base
        se = np.sqrt((g - 1) / g * np.sum((diff - diff.mean(axis=0)) ** 2, axis=0))
        for outcome, error in zip(["DTC", "RSRR"], se, strict=True):
            delta = estimates.loc[label, outcome] - estimates.loc["full", outcome]
            half = t.ppf(0.975, g - 1) * error
            changes.append(dict(sample=label, outcome=outcome, change_pp=delta, jackknife_se=error,
                                ci_low=delta - half, ci_high=delta + half, state_deletions=g))
    first = ["sample", "outcome", "term", "n", "hospital_units", "clusters"]
    tables = [results[first + STATS + ["q_within_12"]], counts, pd.DataFrame(changes)]
    for name, frame in zip(FILES, tables, strict=True):
        frame.to_csv(dest / name, index=False, float_format="%.10g", lineterminator="\n")


if __name__ == "__main__":
    extra = [GENERAL, ARCHIVE, MID, "src/supplementary/volume_history.py", "src/supplementary/period_check.py"]
    with followup(__file__, FILES, extra=extra) as (dest, batch):
        build_results(dest, batch)
