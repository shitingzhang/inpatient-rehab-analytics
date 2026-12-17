"""Check how Model A changes with facility matching, volume and state composition."""

import numpy as np
import pandas as pd
from scipy.stats import t

from src._infra.results import followup, load_inputs, model_a_sample
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import adjusted_pvalues, fit
from src.supplementary.check_linkage import jaccard, norm, provider_names

VOLUMES = {"DTC": "i_019_02_dtc_volume", "RSRR": "i_017_01_ppr_pd_volume"}


def linkage_samples(sample, names):
    if not names.index.is_unique or not sample.ccn_source.is_unique:
        raise ValueError("Expected one-to-one facility links")
    exact = sample.ccn_source.eq(sample.index)
    general = names.loc[sample.ccn_source]
    similarity = pd.Series(
        [jaccard(a, b) for a, b in zip(general, norm(sample.prvdr_name))], index=sample.index
    )
    if similarity.loc[~exact].isna().any():
        raise ValueError("Missing name similarity for a crosswalk match")
    return {
        "exclude_zero_overlap_crosswalk": sample.loc[exact | similarity.gt(0)],
        "exact_ccn_only": sample.loc[exact],
    }


def state_jackknife(sample, y, terms, original):
    # Rebuild the fixed effects after each deletion, including for singleton states.
    deleted = {}
    for state in sorted(sample.state.unique()):
        remaining = sample.loc[sample.state.ne(state)]
        table = fit(remaining, y, terms)
        deleted[state] = table.loc[EXPOSURES, "coef"]
    estimates = pd.DataFrame(deleted)
    groups = len(deleted)
    centered = estimates.sub(estimates.mean(axis=1), axis=0)
    se = np.sqrt((groups - 1) / groups * centered.pow(2).sum(axis=1))
    result = original.loc[EXPOSURES, ["coef"]].copy()
    result["se"] = se
    half_width = t.ppf(0.975, groups - 1) * se
    result["ci_low"] = result.coef - half_width
    result["ci_high"] = result.coef + half_width
    result["p"] = 2 * t.sf(result.coef.abs() / se.replace(0, np.nan), groups - 1)
    result["clusters"] = groups
    result["min_coef"] = estimates.min(axis=1)
    result["omitted_at_min"] = estimates.idxmin(axis=1)
    result["max_coef"] = estimates.max(axis=1)
    result["omitted_at_max"] = estimates.idxmax(axis=1)
    return result


def refits(sample, names, y, terms, outcome):
    for variant, subset in linkage_samples(sample, names).items():
        # The exact matches in this release are all freestanding facilities.
        adjust = [t for t in terms if t != "unit" or subset.unit.nunique() > 1]
        yield variant, subset, fit(subset, y, adjust)
    weights = {"stay_volume": "tot_epsd_stay_cnt"}
    if outcome in VOLUMES:
        weights["quality_measure_volume"] = VOLUMES[outcome]
    for variant, column in weights.items():
        yield variant, sample, fit(sample, y, terms, weights=sample[column])


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    names = provider_names()
    columns = ["coef", "se", "ci_low", "ci_high", "p"]
    comparisons, states = [], []
    for outcome, y in OUTCOMES.items():
        sample = model_a_sample(cohort, members, outcome, terms)
        original = primary.loc[outcome]
        states.append(state_jackknife(sample, y, terms, original).assign(outcome=outcome))
        for variant, subset, table in refits(sample, names, y, terms, outcome):
            comparisons.append(
                table.loc[EXPOSURES, columns].assign(
                    outcome=outcome, variant=variant, n=len(subset),
                    hospital_units=int(subset.unit.sum()), clusters=subset.state.nunique(),
                )
            )

    results = pd.concat(comparisons).reset_index()
    jackknife = pd.concat(states).reset_index()
    jackknife["q_bh_jackknife_12"] = adjusted_pvalues(jackknife.p, "fdr_bh")
    first = ["outcome", "term", "variant", "n", "hospital_units", "clusters"]
    results[first + columns].to_csv(
        dest / "linkage_and_volume.csv", index=False, float_format="%.10g", lineterminator="\n"
    )
    state_columns = [
        "outcome", "term", "clusters", *columns, "q_bh_jackknife_12",
        "min_coef", "omitted_at_min", "max_coef", "omitted_at_max",
    ]
    jackknife[state_columns].to_csv(
        dest / "state_jackknife.csv", index=False, float_format="%.10g", lineterminator="\n"
    )


if __name__ == "__main__":
    files = ["linkage_and_volume.csv", "state_jackknife.csv"]
    with followup(__file__, files, extra=["src/supplementary/check_linkage.py"]) as (dest, batch):
        build_results(dest, batch)
