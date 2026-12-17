"""Plot Model A estimates and check residuals, collinearity, and facility influence."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor

from src._infra.results import followup, load_inputs, model_a_sample
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import clustered_fit, deletion_estimates, design

TITLES = {
    "DTC": "Discharge to community",
    "RSRR": "Readmission",
    "PAY": "Standardized payment",
}
UNITS = {
    "DTC": "Percentage points",
    "RSRR": "Percentage points",
    "PAY": "$1,000 per stay",
}
LABELS = [
    "Group/concurrent (+10 pp)",
    "Co-treatment (+5 pp)",
    "PT share (+5 pp)",
    "SLP share (+5 pp)",
]
BLUE = "#176373"


def forest_plot(primary, dest):
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 3.2), sharey=True, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.16, h_pad=0.08)
    for ax, outcome in zip(axes, OUTCOMES):
        rows = primary.xs(outcome).loc[EXPOSURES]
        ax.errorbar(rows.coef, range(4), xerr=rows.ci_high - rows.coef, fmt="o", color=BLUE, lw=2)
        ax.axvline(0, color="#657481", lw=1, ls="--", zorder=0)
        ax.set(title=TITLES[outcome], xlabel=UNITS[outcome], ylim=(3.6, -0.6))
        ax.set_yticks(range(4), LABELS)
        ax.grid(axis="x", alpha=0.13)
        ax.tick_params(axis="y", length=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
    fig.suptitle("Therapy composition and facility outcomes", x=0.022, ha="left", fontweight="bold")
    fig.supxlabel("Points show adjusted estimates. Lines show 95% confidence intervals.   pp = percentage points.",
                  x=0.022, ha="left", fontsize="medium")
    fig.savefig(dest / "model_a_forest.png", dpi=200, facecolor="white")
    plt.close(fig)


def within_state_vif(sample, terms):
    centered = sample[terms] - sample.groupby("state")[terms].transform("mean")
    values = centered.to_numpy(float)
    return {term: variance_inflation_factor(values, i) for i, term in enumerate(terms)}


def diagnostic_row(axes, outcome, fitted, resid, cook):
    ax, qq, influence = axes
    ax.scatter(fitted, resid, s=7, alpha=0.35, linewidths=0, c=BLUE)
    ax.axhline(0, color="gray", lw=1)
    ax.set(xlabel="Fitted value", ylabel=f"{outcome} residual")
    (normal, ordered), (slope, intercept, _) = stats.probplot(resid)
    qq.scatter(normal, ordered, s=7, c=BLUE, alpha=0.45, linewidths=0)
    qq.plot(normal, slope * normal + intercept, color="gray", lw=1)
    qq.set(xlabel="Theoretical normal quantile", ylabel="Observed residual")
    sorted_d = np.sort(cook)
    influence.plot(np.arange(1, len(cook) + 1), sorted_d, color=BLUE)
    influence.axhline(4 / len(resid), color="gray", ls="--", lw=1)
    influence.set(xlabel="Facility rank by Cook’s D", ylabel="Cook’s D")


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    summary_rows, deletion_rows, vif = [], [], {}
    fig, axes = plt.subplots(3, 3, figsize=(11, 9.5), layout="constrained")
    for ax, title in zip(
        axes[0], ["Residual vs fitted", "Normal Q–Q", "Single-facility influence"]
    ):
        ax.set_title(title, fontweight="bold")

    for i, (outcome, y) in enumerate(OUTCOMES.items()):
        sample = model_a_sample(cohort, members, outcome, terms)
        X, names = design(sample, terms)
        model = clustered_fit(sample[y], X, sample.state)

        row, cook = residual_summary(outcome, sample, model)
        summary_rows.append(row)
        vif[outcome] = within_state_vif(sample, terms)
        for term in EXPOSURES:
            j = names.index(term)
            deleted = deletion_estimates(model, j)
            deletion_rows.append(
                f"| {outcome} | {term} | {model.params[j]:+.3f} | {deleted.min():+.3f} | {deleted.max():+.3f} |"
            )
        diagnostic_row(axes[i], outcome, model.fittedvalues, model.resid, cook)

    forest_plot(primary, dest)
    fig.savefig(dest / "model_a_residual_influence.png", dpi=160, facecolor="white")
    plt.close(fig)
    write_report(dest, summary_rows, deletion_rows, vif, terms)


def residual_summary(outcome, sample, model):
    n = len(sample)
    clusters = sample.state.nunique()
    fitted, resid = model.fittedvalues, model.resid
    influence = model.get_influence()
    valid = 1 - influence.hat_matrix_diag > 1e-10
    with np.errstate(divide="ignore", invalid="ignore"):
        cook = influence.cooks_distance[0][valid]
    quartile = pd.qcut(fitted, 4, labels=False)
    rms = [np.sqrt(np.mean(resid[quartile == j] ** 2)) for j in range(4)]
    row = (
        f"| {outcome} | {n} | {clusters} | {stats.skew(resid, bias=False):.2f} | "
        f"{stats.kurtosis(resid, bias=False):.2f} | "
        + " / ".join(f"{x:.2f}" for x in rms)
        + f" | {(cook > 4 / n).sum()} | {cook.max():.3f} | {(~valid).sum()} |"
    )
    return row, cook


def write_report(dest, summary_rows, deletion_rows, vif, terms):
    vif_rows = [
        "| " + term + " | " + " | ".join(f"{vif[o][term]:.2f}" for o in OUTCOMES) + " |"
        for term in terms
    ]
    report = [
        "# Model A diagnostics",
        "",
        "RMSE is shown by quartile of fitted value. Units are percentage points for DTC and RSRR, thousands of dollars for PAY.",
        "",
        "| Outcome | Facilities | State groups | Residual skew | Excess kurtosis | RMSE Q1 / Q2 / Q3 / Q4 | Cook’s D > 4/n | Max D | Unit leverage |",
        "|---|---:|---:|---:|---:|---|---:|---:|---:|",
        *summary_rows,
        "",
        "![Residuals, Q–Q plots and Cook’s distances](model_a_residual_influence.png)",
        "",
        "Deletion ranges and Cook’s D exclude facilities with leverage equal to one.",
        "",
        "| Outcome | Exposure | Full estimate | Minimum after deletion | Maximum after deletion |",
        "|---|---|---:|---:|---:|",
        *deletion_rows,
        "",
        "Variance inflation factors use within-state deviations.",
        "",
        "| Predictor | DTC VIF | RSRR VIF | PAY VIF |",
        "|---|---:|---:|---:|",
        *vif_rows,
        "",
    ]
    (dest / "model_a_diagnostics.md").write_text("\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    files = ["model_a_diagnostics.md", "model_a_forest.png", "model_a_residual_influence.png"]
    with followup(__file__, files) as (dest, batch):
        build_results(dest, batch)
