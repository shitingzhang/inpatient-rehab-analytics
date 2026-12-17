"""Refit Model A after excluding two sets of uncertain facility links.

Run python run.py and python -m src.supplementary.check_linkage first.
The two exclusions were specified after the main analysis and are tested
separately against its original sample.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src._infra.results import checked_results, followup, load_inputs, shared_model_a
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import cross_check, fit

OUT = Path('data/processed/linkage_sensitivity')
LINKAGE = Path('data/processed/linkage_audit/linkage_check.csv')
L1_FINGERPRINT = 'c4f6f60ce0cd92aa45df8c16b2a8ce113b89e022c144bd8a08dbaa242ae162b2'
FILES = ["all_36_comparison.csv", "model_checks.csv", "membership_private.csv",
         "all_model_terms.csv", "comparison.md", "verification.json"]


def identifier_digest(identifiers):
    return hashlib.sha256(('\n'.join(sorted(identifiers)) + '\n').encode()).hexdigest()


def registered_exclusions(linkage, sample_ids):
    if not linkage.ccn.is_unique or not linkage.ccn_source.is_unique:
        raise ValueError('Duplicate linkage key')
    low = linkage.low_confidence.astype('string').str.strip().str.lower()
    if not low.isin(['true', 'false']).all():
        raise ValueError('Invalid low-confidence flag')
    flags = low.eq('true') | linkage.link.eq('crosswalk: ambiguous_resolved')
    ids = set(linkage.loc[linkage.ccn.isin(sample_ids) & flags, 'ccn'])
    if identifier_digest(ids) != L1_FINGERPRINT:
        raise ValueError('Registered L1 identifiers changed; review and register a new version')
    single = linkage.loc[linkage.ccn_source.eq('26T141'), 'ccn']
    if list(single) != ['260141'] or '260141' not in sample_ids:
        raise ValueError('Registered L2 link changed')
    return {"A_original": set(), "L1_exclude_fixed_28": ids, "L2_exclude_260141": {"260141"}}


def fit_with_checks(sample, outcome, terms):
    table = fit(sample, outcome, terms)
    checks = cross_check(sample, outcome, terms, table)
    checks.update(
        rank=checks["design_columns"],  # fit rejects a rank-deficient matrix
        reference_state=min(sample.state),
        singleton_clusters=int(sample.state.value_counts().eq(1).sum()),
        physician_owned_n=int(sample.physician.eq(1).sum()),
        physician_owned_states=int(sample.loc[sample.physician.eq(1), "state"].nunique()),
        status="success",
    )
    return table, checks


def comparison_rows(table, original, saved, variant, outcome, n, clusters):
    """Only the original Model A estimates have multiplicity-adjusted p-values."""
    rows = table.loc[EXPOSURES].copy()
    baseline = original.loc[EXPOSURES, "coef"]
    rows["delta_from_A"] = rows.coef - baseline
    rows["same_direction_as_A"] = np.sign(rows.coef) == np.sign(baseline)
    rows["ci_includes_zero"] = (rows.ci_low <= 0) & (rows.ci_high >= 0)
    original_fit = variant == "A_original"
    rows["q_bh_A_only"] = saved.q_bh_primary_12 if original_fit else np.nan
    rows["multiplicity"] = "BH across original A 12 only" if original_fit else "unadjusted sensitivity"
    details = pd.DataFrame(dict(variant=variant, outcome=outcome, term=rows.index,
                                status="success", n=n, clusters=clusters))
    return pd.concat([details, rows.reset_index(drop=True)], axis=1)


def write_report(dest, results):
    lines = ["# Linkage sensitivity", "",
             "Exploratory refits after Model A. Intervals and p-values are unadjusted.",
             "Rates are in percentage points and payment is in thousands of dollars per stay.",
             "Group or concurrent share changes by 10 percentage points and other shares by 5.", "",
             "| Outcome | Exposure | A | L1 | L2 |", "|---|---|---|---|---|"]
    for (outcome, term), group in results.groupby(["outcome", "term"], sort=False):
        cells = [f"{r.coef:.4f} [{r.ci_low:.4f}, {r.ci_high:.4f}], p={r.p:.6g}" for r in group.itertuples()]
        lines.append("| " + " | ".join([outcome, term, *cells]) + " |")
    (dest / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_results(dest, primary):
    cohort, members, saved = load_inputs(primary)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    links = pd.read_csv(LINKAGE, dtype={"ccn": str, "ccn_source": str})
    baseline = shared_model_a(cohort, members, terms)
    exclusions = registered_exclusions(links, set(baseline.index))

    original, checks = {}, []
    estimates, diagnostics, membership, full = [], [], [], []
    # Reproduce all three original fits before applying either exclusion separately.
    for variant, excluded in exclusions.items():
        sample = baseline.drop(index=list(excluded))
        for outcome, y in OUTCOMES.items():
            table, diag = fit_with_checks(sample, y, terms)
            reference = saved.loc[outcome]
            if variant == "A_original":
                columns = ["coef", "se", "ci_low", "ci_high", "p"]
                actual = table.loc[EXPOSURES, columns]
                expected = reference.loc[EXPOSURES, columns]
                np.testing.assert_allclose(actual, expected, atol=1e-10, rtol=0, equal_nan=False)
                error = float((actual - expected).abs().to_numpy().max())
                checks.append(dict(outcome=outcome, max_error=error))
                original[outcome] = table

            n, clusters = len(sample), diag["clusters"]
            estimates.append(comparison_rows(table, original[outcome], reference, variant, outcome, n, clusters))
            details = dict(variant=variant, outcome=outcome, n=n, excluded_n=len(excluded))
            details.update(diag)
            diagnostics.append(details)
            membership.append(sample.index.to_frame(index=False).assign(variant=variant, outcome=outcome))
            full.append(table.reset_index().assign(variant=variant, outcome=outcome, n=n, clusters=clusters))

    results = pd.concat(estimates, ignore_index=True)
    results.to_csv(dest / "all_36_comparison.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(dest / "model_checks.csv", index=False)
    pd.concat(membership).to_csv(dest / "membership_private.csv", index=False)
    pd.concat(full).to_csv(dest / "all_model_terms.csv", index=False)
    write_report(dest, results)
    verification = dict(post_results=True, registered_before_fit=True, baseline_checks=checks,
                        successful_model_count=len(full), successful_new_model_count=len(full) - len(original),
                        errors=[], L1_identifier_sha256=L1_FINGERPRINT)
    (dest / "verification.json").write_text(json.dumps(verification, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--show-current', action='store_true', help='Print the latest successful result directory')
    if parser.parse_args().show_current:
        print(checked_results(OUT))
        return
    with followup(__file__, FILES, extra=[LINKAGE, "src/supplementary/check_linkage.py"], root=OUT) as (dest, primary):
        build_results(dest, primary)


if __name__ == '__main__':
    main()
