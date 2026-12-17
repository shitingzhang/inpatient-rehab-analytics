"""Refit Model A after weighting facilities by setting and stay volume."""

import numpy as np
import pandas as pd

from src._infra.results import followup, load_inputs, model_a_sample, load_outcome_sample
from src.cohort import imp_terms, MODEL_B, ADJUST, EXPOSURES, OUTCOMES
from src.regression import fit

LABELS = {
    "group10": "Group/concurrent (+10 pp)",
    "cotreat5": "Co-treatment (+5 pp)",
    "pt5": "PT share (+5 pp)",
    "slp5": "SLP share (+5 pp)",
}


def selection_weights(target, sample):
    strata = target[["unit", "tot_epsd_stay_cnt"]].copy()
    if strata.isna().any().any() or set(strata.unit) != {0, 1}:
        raise ValueError("Invalid facility setting or stay volume")
    strata["quartile"] = pd.qcut(strata.tot_epsd_stay_cnt, 4, labels=False) + 1
    keys = ["unit", "quartile"]
    retained = strata.loc[sample.index]
    counts = strata.groupby(keys).size().to_frame("eligible")
    counts["retained"] = retained.groupby(keys).size()
    if len(counts) != 8 or counts.retained.isna().any():
        raise ValueError("Every target stratum requires retained facilities")
    counts["weight"] = counts.eligible / counts.retained
    weighted = retained.join(counts.weight, on=keys, validate="many_to_one")
    return weighted.weight, counts


def balance_table(target, weights):
    """Compare retained facilities with all eligible facilities on a fixed scale."""
    values = target[[*ADJUST, "tot_epsd_stay_cnt", *EXPOSURES]].astype(float)
    states = pd.get_dummies(target.state, prefix="state", dtype=float)
    values = values.join(states)
    retained = values.loc[weights.index]
    means = pd.DataFrame({
        "eligible_mean": values.mean(),
        "retained_mean": retained.mean(),
        "weighted_mean": np.average(retained, axis=0, weights=weights),
        "eligible_sd": values.std(ddof=0),
    })
    scale = means.eligible_sd.replace(0, np.nan)
    means["smd_before"] = (means.retained_mean - means.eligible_mean) / scale
    means["smd_after"] = (means.weighted_mean - means.eligible_mean) / scale
    return means.rename_axis("term")


def interval(row, factor, precision):
    return (
        f"{row.coef * factor:+.{precision}f} "
        f"[{row.ci_low * factor:+.{precision}f}, {row.ci_high * factor:+.{precision}f}]"
    )


def build_results(dest, batch):
    cohort, members, saved = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    comparisons, coverage, cells, balances = [], [], [], {}
    for outcome, y in OUTCOMES.items():
        sample = model_a_sample(cohort, members, outcome, terms)
        target = load_outcome_sample(cohort, members, MODEL_B, outcome)
        weights, counts = selection_weights(target, sample)
        balances[outcome] = balance_table(target, weights)
        reference = saved.loc[outcome]
        groups = sample.state.nunique()
        weighted = fit(sample, y, terms, weights=weights)
        effective_n = weights.sum() ** 2 / weights.pow(2).sum()
        coverage.append(
            f"| {outcome} | {len(sample)} | {len(target)} | {groups} | {weights.min():.3f}–{weights.max():.3f} | {effective_n:.1f} |"
        )
        for (unit, quartile), cell in counts.iterrows():
            label = "Hospital unit" if unit else "Freestanding"
            cells.append(
                f"| {outcome} | {label} | Q{quartile} | {cell.retained:.0f} | {cell.eligible:.0f} | {cell.weight:.3f} |"
            )
        factor, digits = (1000, 0) if outcome == "PAY" else (1, 3)
        for term in EXPOSURES:
            source, result = reference.loc[term], weighted.loc[term]
            delta = factor * (result.coef - source.coef)
            comparisons.append(
                f"| {outcome} | {LABELS[term]} | {interval(source, factor, digits)} | "
                f"{interval(result, factor, digits)} | {delta:+.{digits}f} |"
            )

    write_report(dest, balances, comparisons, coverage, cells)


def balance_rows(balances):
    state_terms = [term for term in balances["DTC"].index if term.startswith("state_")]
    groups = {"Adjustment variables": ADJUST, "State indicators": state_terms, "Therapy shares": EXPOSURES}
    for name, terms in groups.items():
        for outcome, table in balances.items():
            before = table.loc[terms, "smd_before"].abs()
            after = table.loc[terms, "smd_after"].abs()
            yield (f"| {name} | {outcome} | {before.max():.3f} ({before.idxmax()}) | "
                   f"{after.max():.3f} ({after.idxmax()}) |")


def write_report(dest, balances, comparisons, coverage, cells):
    balance = pd.concat(balances, names=["outcome", "term"])
    balance.to_csv(dest / "selection_balance.csv", float_format="%.10g", lineterminator="\n")
    report = [
        "# Model A after selection weighting",
        "",
        "Rates are in percentage points and payments in dollars per stay. Intervals condition on the weights.",
        "",
        "| Outcome | Higher share | Original A [95% CI] | Weighted A [95% CI] | Change |",
        "|---|---|---:|---:|---:|",
        *comparisons,
        "",
        "## Covariate balance",
        "",
        "Each [standardized difference](selection_balance.csv) uses the eligible sample standard deviation.",
        "",
        "| Variables | Outcome | Largest absolute SMD before | After |",
        "|---|---|---:|---:|",
        *balance_rows(balances),
        "",
        "## Coverage",
        "",
        "| Outcome | Retained A | Eligible B | State groups in A | Weight range | Kish effective sample size |",
        "|---|---:|---:|---:|---:|---:|",
        *coverage,
        "",
        "Each stratum weight equals the eligible count divided by the retained count.",
        "",
        "| Outcome | Setting | Stay quartile | Retained | Eligible | Weight |",
        "|---|---|---|---:|---:|---:|",
        *cells,
        "",
    ]
    (dest / "selection_weighted_regression.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("\n".join(comparisons + coverage))


if __name__ == "__main__":
    files = ["selection_weighted_regression.md", "selection_balance.csv"]
    with followup(__file__, files) as (dest, batch):
        build_results(dest, batch)
