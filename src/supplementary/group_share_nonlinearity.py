"""Compare linear and spline fits for the share of group or concurrent therapy."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import t

from src._infra.results import followup, load_inputs, model_a_sample
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import adjusted_pvalues, clustered_fit, design

KNOTS = np.array([0.0, 5.0, 15.0, 30.0])
NAMES = {
    "DTC": "Community discharge",
    "RSRR": "Readmission",
    "PAY": "Standardized payment",
}


def basis(share):
    """Truncated powers with linear tails. Inputs are percentage points."""
    x = np.asarray(share) / 10
    knots = KNOTS / 10
    cubes = np.maximum(x[:, None] - knots, 0) ** 3
    fractions = (knots[-1] - knots[:2]) / (knots[-1] - knots[-2])
    bends = cubes[:, :2] - cubes[:, [-2]] * fractions + cubes[:, [-1]] * (fractions - 1)
    return np.column_stack([x, bends])


def contrast(fit, vectors):
    # The first three columns span the exposure curve. All other columns cancel.
    coef = fit.params[:3]
    cov = fit.cov_params()[:3, :3]
    means = vectors @ coef
    variances = np.sum((vectors @ cov) * vectors, axis=1)
    if (variances < -1e-10).any():
        raise ValueError("Negative contrast variance")
    errors = t.ppf(0.975, fit.df_resid_inference) * np.sqrt(np.maximum(variances, 0))
    return np.column_stack([means, means - errors, means + errors])


def curvature_test(fit):
    matrix = np.zeros((2, len(fit.params)))
    matrix[:, 1:3] = np.eye(2)  # Jointly test the two nonlinear spline terms.
    if np.linalg.matrix_rank(matrix @ fit.cov_params() @ matrix.T) != 2:
        raise ValueError("Non-estimable curvature test")
    test = fit.f_test(matrix)
    return float(test.fvalue), float(test.pvalue)


def curve_vectors(grid):
    at = basis(np.array([0.0, 10.0, 20.0, 30.0]))
    low, high = at[1] - at[0], at[3] - at[2]
    return np.vstack([low, high, high - low, basis(grid) - at[0]])


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    tests, effects, support = [], [], []
    fig, axes = plt.subplots(2, 3, figsize=(12, 5.7), sharex="col",
                             height_ratios=[3, 1], layout="constrained")
    for i, (outcome, column) in enumerate(OUTCOMES.items()):
        sample = model_a_sample(cohort, members, outcome, terms)
        linear = primary.loc[outcome]
        x = 10 * sample.group10.to_numpy()
        if x.min() != 0 or x.max() < KNOTS[-1]:
            raise ValueError(
                "The planned endpoints require observations at zero and through 30%"
            )
        other_terms = [term for term in terms if term != "group10"]
        controls, _ = design(sample, other_terms)
        predictors = np.column_stack([basis(x), controls])
        fit = clustered_fit(sample[column], predictors, sample.state)
        fval, p = curvature_test(fit)
        tests.append((outcome, len(sample), sample.state.nunique(), fval, p))
        grid = np.linspace(0.0, x.max(), 251)
        estimates = contrast(fit, curve_vectors(grid))
        factor, digits = (1000, 0) if outcome == "PAY" else (1, 3)
        cells = []
        for mean, lo, hi in estimates[:3] * factor:
            cells.append(f"{mean:+.{digits}f} [{lo:+.{digits}f}, {hi:+.{digits}f}]")
        effects.append("| " + " | ".join([outcome, *cells]) + " |")
        boundaries = [-1, 0, 5, 10, 20, 30, np.inf]
        bins = pd.cut(pd.Series(x), boundaries).value_counts(sort=False)
        support.append(
            "| " + " | ".join(map(str, [outcome, *bins])) + f" | {x.max():.2f} |"
        )
        plot_curve(axes[0, i], axes[1, i], x, grid, estimates, linear, outcome, factor)
    fig.suptitle(
        "Adjusted difference relative to a facility at 0% group/concurrent therapy"
    )
    fig.savefig(dest / "group_share_nonlinearity.png", dpi=170, facecolor="white")
    plt.close(fig)

    write_report(dest, tests, effects, support)


def plot_curve(ax, hist, x, grid, estimates, linear, outcome, factor):
    mean, low, high = (estimates[3:] * factor).T
    ax.fill_between(grid, low, high, color="#a5d5d4", alpha=0.65, label="Pointwise 95% CI")
    ax.plot(grid, mean, color="#12696b", lw=2.3, label="Spline")
    linear_change = grid / 10 * linear.loc["group10", "coef"] * factor
    ax.plot(grid, linear_change, "--", color="#8c492a", label="Linear")
    ax.axhline(0, color="0.4", lw=0.7)
    ax.set(title=NAMES[outcome], ylabel="Dollars per stay" if outcome == "PAY" else "Percentage points")
    if outcome == "DTC":
        ax.legend(frameon=False, fontsize=8)
    hist.hist(x, bins=np.arange(0, x.max() + 2, 2), color="#577586")
    hist.set(
        xlabel="Group/concurrent share (%)",
        ylabel="Facilities",
        xlim=(-1, np.ceil(x.max())),
    )


def write_report(dest, tests, effects, support):
    holm = adjusted_pvalues([row[-1] for row in tests], method="holm")
    rows = [
        f"| {outcome} | {n} | {g} | {fval:.3f} | {p:.4g} | {adj:.4g} |"
        for (outcome, n, g, fval, p), adj in zip(tests, holm)
    ]
    report = [
        "# Group or concurrent therapy share",
        "",
        "The spline uses knots at 0%, 5%, 15% and 30%. Holm adjustment covers three curvature tests.",
        "",
        "| Outcome | Facilities | State groups | Curvature F | Raw p | Holm p |",
        "|---|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "Rates are in percentage points and payment in dollars per stay. Intervals are pointwise.",
        "",
        "| Outcome | 0% to 10% [95% CI] | 20% to 30% [95% CI] | Second change minus first [95% CI] |",
        "|---|---:|---:|---:|",
        *effects,
        "",
        "![Adjusted curves and exposure histograms](group_share_nonlinearity.png)",
        "",
        "## Exposure support",
        "",
        "| Outcome | Exactly 0% | (0, 5]% | (5, 10]% | (10, 20]% | (20, 30]% | Above 30% | Maximum (%) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *support,
        "",
    ]
    (dest / "group_share_nonlinearity.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("\n".join(rows + effects + support))


if __name__ == "__main__":
    files = ["group_share_nonlinearity.md", "group_share_nonlinearity.png"]
    with followup(__file__, files) as (dest, batch):
        build_results(dest, batch)
