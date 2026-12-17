"""Compare Model A payment estimates with a Gamma GLM on the same facilities.

Run from the project root: python -m src.supplementary.payment_gamma_sensitivity
"""

import numpy as np
import statsmodels.api as sm
from scipy.stats import t

from src._infra.results import followup, load_inputs, model_a_sample
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import design

LABELS = {
    "group10": "Group/concurrent (+10 pp)",
    "cotreat5": "Co-treatment (+5 pp)",
    "pt5": "PT share (+5 pp)",
    "slp5": "SLP share (+5 pp)",
}


def dollar_contrast(fit, X, j, critical):
    shifted = X.copy()
    shifted[:, j] += 1
    base = fit.fittedvalues
    higher = fit.predict(shifted)
    diff = 1000 * np.mean(higher - base)
    # With a log link, the gradient of each predicted mean is that mean times its design row.
    gradient = 1000 * np.mean(higher[:, None] * shifted - base[:, None] * X, axis=0)
    se = np.sqrt(gradient @ fit.cov_params() @ gradient)
    if not np.isfinite(se) or se <= 0:
        raise ValueError("Invalid dollar-contrast standard error")
    return diff, diff - critical * se, diff + critical * se


def interval(values):
    estimate, low, high = values
    return f"{estimate:+,.0f} [{low:+,.0f}, {high:+,.0f}]"


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    sample = model_a_sample(cohort, members, "PAY", terms)
    y = sample[OUTCOMES["PAY"]].to_numpy()
    if np.any(y <= 0):
        raise ValueError("Gamma payment analysis requires positive payments")
    primary = primary.loc["PAY"]
    X, names = design(sample, terms)
    g = sample.state.nunique()
    columns = ["coef", "ci_low", "ci_high"]
    groups = sample.state.to_numpy()
    model = sm.GLM(y, X, family=sm.families.Gamma(link=sm.families.links.Log()))
    fit = model.fit(
        maxiter=200,
        tol=1e-11,
        cov_type="cluster",
        cov_kwds={"groups": groups, "use_correction": True},
        use_t=True,
    )
    if not fit.converged or not np.isfinite(fit.params).all():
        raise RuntimeError("The Gamma model did not produce a converged finite fit")

    rows = []
    critical = t.ppf(0.975, g - 1)
    for term in EXPOSURES:
        gamma = dollar_contrast(fit, X, names.index(term), critical)
        linear = primary.loc[term, columns].to_numpy(float) * 1000
        rows.append(f"| {LABELS[term]} | {interval(linear)} | {interval(gamma)} |")

    write_report(dest, rows, len(sample), g, fit.fit_history["iteration"])


def write_report(dest, rows, facilities, states, iterations):
    report = [
        "# Standardized Medicare payment differences in dollars per stay",
        "",
        f"Both models use the same {facilities:,} facilities across {states} state groups.",
        "Gamma differences average facility predictions. Pointwise intervals use the delta method.",
        "",
        "| Higher share | Original OLS [95% CI] | Gamma with log link [95% CI] |",
        "|---|---:|---:|",
        *rows,
        "",
        f"The Gamma fit converged in {iterations} iterations.",
        "",
    ]
    (dest / "payment_gamma_sensitivity.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("\n".join(rows))


if __name__ == "__main__":
    files = ["payment_gamma_sensitivity.md"]
    with followup(__file__, files) as (dest, batch):
        build_results(dest, batch)
