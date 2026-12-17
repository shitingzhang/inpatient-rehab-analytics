"""Fit Model A and its two sample and adjustment comparisons."""

import json

import pandas as pd

from src.utils import OUTPUT
from src.cohort import imp_terms, MODEL_A, MODEL_B, MODEL_C, ADJUST, EXPOSURES, OUTCOMES, construct
from src.regression import adjusted_pvalues, cross_check, fit


def complete_cases(sample, columns, outcome, flow):
    """Count each exclusion at the first missing variable, in model order."""
    for term in columns:
        before = len(sample)
        sample = sample.dropna(subset=[term])
        flow.append({
            "outcome": outcome, "required_term": term, "before": before,
            "missing_dropped": before - len(sample), "remaining": len(sample),
        })
    return sample


def describe(sample, outcome, group):
    return dict(outcome=outcome, group=group, n=len(sample),
                median_beneficiaries=sample.bene_dstnct_cnt.median(),
                median_stays=sample.tot_epsd_stay_cnt.median(),
                mean_risk=sample.risk.mean(), mean_age=sample.age.mean(),
                hospital_unit_pct=100 * sample.unit.mean(),
                for_profit_pct=100 * sample.for_profit.mean())


def fit_models():
    """Select the eligible and complete samples separately for each outcome."""
    cohort, audit = construct()
    terms = EXPOSURES + ADJUST
    impairments = imp_terms(cohort)
    flow, characteristics = [], []
    coefficients, checks, members = [], [], []

    for outcome, column in OUTCOMES.items():
        reported = cohort.dropna(subset=[column])
        eligible = complete_cases(reported, ["state"] + terms, outcome, flow)
        complete = complete_cases(eligible, impairments, outcome, flow)
        excluded = eligible.drop(index=complete.index)
        characteristics.append(describe(complete, outcome, "retained_complete"))
        characteristics.append(describe(excluded, outcome, "excluded_unknown"))

        # Compare A with C to isolate adjustment, and B with C to isolate selection.
        models = [
            (MODEL_A, complete, terms + impairments),
            (MODEL_B, eligible, terms),
            (MODEL_C, complete, terms),
        ]
        for model, sample, predictors in models:
            estimates = fit(sample, column, predictors)
            check = cross_check(sample, column, predictors, estimates)
            checks.append(dict(model=model, outcome=outcome, **check))
            members.append(sample[["ccn"]].assign(model=model, outcome=outcome))
            coefficients.append(estimates.reset_index().assign(
                model=model, outcome=outcome, n=len(sample), clusters=sample.state.nunique()
            ))

    tables = {
        "all_model_terms": pd.concat(coefficients, ignore_index=True),
        "sample_flow": pd.DataFrame(flow),
        "retained_excluded_characteristics": pd.DataFrame(characteristics),
        "statsmodels_checks": pd.DataFrame(checks),
        "model_membership_private": pd.concat(members),
        "cohort_private": cohort,
    }
    return tables, audit


def therapy_estimates(all_terms):
    """Report four shares per model and adjust only the 12 Model A tests."""
    columns = ["model", "outcome", "term", "n", "clusters", "coef", "se", "ci_low", "ci_high", "p"]
    therapy = all_terms["term"].isin(EXPOSURES)
    results = all_terms.loc[therapy, columns].copy()
    primary = results["model"] == MODEL_A
    if primary.sum() != 12 or len(results) != 36:
        raise ValueError("Expected 12 primary estimates and 36 estimates overall")
    results.loc[primary, "q_bh_primary_12"] = adjusted_pvalues(results.loc[primary, "p"], "fdr_bh")

    return results


def run_analysis(hashes):
    tables, audit = fit_models()
    audit["source_sha256"] = hashes
    results = therapy_estimates(tables["all_model_terms"])
    primary = results.loc[results["model"] == MODEL_A]
    tables["all_36_estimates"] = results
    tables["primary_12"] = primary

    for name, table in tables.items():
        table.to_csv(OUTPUT / f"{name}.csv", index=False, lineterminator="\n")
    (OUTPUT / "data_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(primary.to_string(index=False))
