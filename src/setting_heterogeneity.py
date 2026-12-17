"""Explore whether Model A's group/concurrent slope differs by facility setting."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src._infra.results import followup, load_inputs, shared_model_a
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.model_a_robustness import linkage_samples
from src.regression import clustered_fit, deletion_estimates, design, holm
from src.supplementary.check_linkage import provider_names
from src.supplementary.group_share_nonlinearity import basis

FILES = [
    "setting_support.csv", "setting_contrasts.csv", "setting_influence.csv", "setting_fit.csv",
    "setting_heterogeneity.png",
]
SETTINGS = ["freestanding", "hospital_unit"]
BANDS = ["zero", "to5", "to10", "to15", "to20", "to30", "above30"]


def check_setting(s):
    """Verify the facility type against original IRF certification numbers."""
    ids = s.ccn_source.astype("string").fillna("")
    hospital = ids.str.fullmatch(r"\d{2}[RT]\d{3}")
    standalone = ids.str.fullmatch(r"\d{6}") & ids.str[-4:].between("3025", "3099")
    if not ((hospital & s.unit.eq(1)) | (standalone & s.unit.eq(0))).all():
        raise ValueError("Unexpected IRF certification number or setting")


def support(s, sample, terms):
    if not s.group10.between(0, 10).all() or not s.tot_epsd_stay_cnt.gt(0).all():
        raise ValueError("Invalid therapy share or Medicare stay count")
    # Omitting the setting interaction combines the two slopes in these proportions.
    matrix = linear_design(s, [t for t in terms if s[t].nunique() > 1])
    pooled = np.delete(matrix, 1, axis=1)
    unit_weight = np.linalg.lstsq(pooled, matrix[:, 1], rcond=None)[0][0]
    rows = []
    for unit, label in enumerate(SETTINGS):
        group = s.loc[s.unit.eq(unit)]
        share = 10 * group.group10
        counts = pd.cut(share, [-1, 0, 5, 10, 15, 20, 30, np.inf]).value_counts(sort=False)
        volume = group.tot_epsd_stay_cnt
        rows.append(
            dict(
                sample=sample,
                setting=label,
                n=len(group),
                states=group.state.nunique(),
                states_with_share_variation=int(group.groupby("state").group10.nunique().gt(1).sum()),
                slope_weight=unit_weight if unit else 1 - unit_weight,
                direct_ids=int(group.ccn_source.eq(group.index).sum()),
                r_units=int(group.ccn_source.str[2].eq("R").sum()),
                for_profit=int(group.for_profit.sum()),
                p10_stays=volume.quantile(0.1),
                median_stays=volume.median(),
                p90_stays=volume.quantile(0.9),
                p25=share.quantile(0.25),
                median=share.median(),
                p75=share.quantile(0.75),
                **dict(zip(BANDS, counts, strict=True)),
            )
        )
    return pd.DataFrame(rows)


def linear_design(s, terms):
    # The first two coefficients give the freestanding slope and the unit minus
    # freestanding difference. Keep the setting main effect in the adjustment set.
    other, _ = design(s, terms, True)
    return np.column_stack([s.group10, s.group10 * s.unit, other])


def influence(s, terms, fit):
    """Ranges for the full-sample interaction. No facility identifiers are exported."""
    deleted = deletion_estimates(fit, 1)
    states = []
    for state in s.state.unique():
        keep = s.state.ne(state)
        matrix = linear_design(s.loc[keep], terms)
        reduced = clustered_fit(fit.model.endog[keep], matrix, s.loc[keep, "state"])
        states.append(reduced.params[1])
    return {
        "facility_deletions": len(deleted),
        "facility_min": deleted.min(),
        "facility_max": deleted.max(),
        "state_deletions": len(states),
        "state_min": min(states),
        "state_max": max(states),
    }


def slope_models(s, x):
    """Keep both main effects and the same discharge sample in all four fits."""
    y = s[OUTCOMES["DTC"]]
    groups = s.state
    base = np.delete(x, 1, axis=1)  # Drop the therapy × setting interaction.
    # At 300 stays the interaction is zero. Each doubling adds one unit.
    volume = s.group10 * np.log2(s.tot_epsd_stay_cnt / 300)
    return {
        "common": clustered_fit(y, base, groups),
        "setting": clustered_fit(y, x, groups),
        "volume": clustered_fit(y, np.column_stack([base, volume]), groups),
        "both": clustered_fit(y, np.column_stack([x, volume]), groups),
    }


def squared_error(X, y):
    # Dropping a state can leave empty indicator columns. We only need the fitted values.
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    residuals = y - X @ beta
    return residuals @ residuals


def added_fit(X, y, interactions):
    """Share of remaining variation explained by each interaction."""
    baseline = squared_error(X, y)
    if baseline <= 0:
        raise ValueError("No unexplained variation in the baseline model")
    gains = []
    for term in interactions.T:
        expanded = np.column_stack([X, term])
        gains.append(1 - squared_error(expanded, y) / baseline)
    return gains


def contrasts(fit, s, outcome, variant, free=None, difference=None, change=10):
    """Estimate both slopes and their difference with the full joint covariance."""
    if free is None:
        free, difference = np.eye(2, len(fit.params))
    vectors = {"freestanding": free, "hospital_unit": free + difference, "unit_minus_free": difference}
    if variant in ("volume_interaction", "state_setting_volume"):
        doubling = np.zeros_like(free)
        doubling[-1] = 1
        vectors["change_per_volume_doubling"] = doubling
    test = fit.t_test(np.stack(list(vectors.values())))
    intervals = test.conf_int()
    if not np.isfinite(intervals).all() or not np.isfinite(test.pvalue).all():
        raise ValueError(f"Invalid contrast for {outcome}, {variant}")
    for j, name in enumerate(vectors):
        yield {
            "outcome": outcome,
            "variant": variant,
            "contrast": name,
            "share_change_pp": change,
            "n": len(s),
            "hospital_units": int(s.unit.sum()),
            "clusters": s.state.nunique(),
            "coef": test.effect[j],
            "se": test.sd[j],
            "ci_low": intervals[j, 0],
            "ci_high": intervals[j, 1],
            "p": test.pvalue[j],
        }


def deletion_gains(base, interactions, y, states):
    """Volume minus setting in partial R² when each enters first, omitting one state."""
    for state in np.unique(states):
        keep = states != state
        setting, volume = added_fit(base[keep], y[keep], interactions[keep])
        yield volume - setting


def compare_slopes(models):
    """Compare nested fits and the paired change in the unit-minus-free slope."""
    common, setting = models["common"], models["setting"]
    volume, both = models["volume"], models["both"]
    base, x = common.model.exog, setting.model.exog
    interactions = both.model.exog[:, [1, -1]]
    # The omitted-variable identity gives the shift and its interval conditional on X.
    scale = -np.linalg.lstsq(x, interactions[:, 1], rcond=None)[0][1]
    shift = both.params[1] - setting.params[1]
    lo, hi = sorted(scale * both.conf_int()[-1])

    # Remove all common predictors before comparing the two interaction columns.
    residuals = interactions - base @ np.linalg.lstsq(base, interactions, rcond=None)[0]
    states = common.cov_kwds["groups"]
    gains = np.array(list(deletion_gains(base, interactions, common.model.endog, states)))
    return dict(
        n=int(common.nobs), clusters=len(gains),
        **{f"r2_{k}": fit.rsquared for k, fit in models.items()},
        **{f"adj_r2_{k}": fit.rsquared_adj for k, fit in models.items()},
        partial_r2_setting_after_volume=1 - both.ssr / volume.ssr,
        partial_r2_volume_after_setting=1 - both.ssr / setting.ssr,
        interaction_partial_r=np.corrcoef(residuals.T)[0, 1],
        deletions_favor_volume=int((gains > 0).sum()),
        deletion_gain_min=gains.min(), deletion_gain_max=gains.max(),
        gap_setting=setting.params[1], gap_both=both.params[1],
        se_setting=setting.bse[1], se_both=both.bse[1],
        gap_shift=shift, shift_low=lo, shift_high=hi,
        # Change in the upper CI endpoint = gap shift + change in half-width.
        half_width_change=(np.ptp(both.conf_int()[1]) - np.ptp(setting.conf_int()[1])) / 2,
    )


def curve_checks(s, X, y):
    """Compare a shared curve with separate curves for the two settings."""
    curve = basis(10 * s.group10.to_numpy())
    values, states = s[y].to_numpy(), s.state.to_numpy()
    extended = np.column_stack([X, curve[:, 1:]])
    fit = clustered_fit(values, extended, states)
    free, gap = np.eye(2, extended.shape[1])
    free[-2:] = (basis([10])[0] - basis([0])[0])[1:]
    yield from contrasts(fit, s, "DTC", "shared_curvature", free, gap)

    # Give each setting its own spline and compare equal five-point changes.
    both = np.column_stack([curve, curve * s.unit.to_numpy()[:, None], X[:, 2:]])
    fit = clustered_fit(values, both, states)
    for start in (0, 5, 10):
        change = np.diff(basis([start, start + 5]), axis=0)[0]
        free, gap = np.zeros((2, both.shape[1]))
        free[:3] = gap[3:6] = change
        yield from contrasts(fit, s, "DTC", f"spline_{start}_{start + 5}", free, gap, change=5)


def restricted_checks(s, terms, y, common):
    matched = linkage_samples(s, provider_names())["exclude_zero_overlap_crosswalk"]
    for label, sub in [
        ("positive_only", s.loc[s.group10.gt(0)]),
        ("through20", s.loc[s.group10.le(2)]),
        ("through10", s.loc[s.group10.le(1)]),
        ("name_check", matched),
        ("common_volume", common),
    ]:
        # Constant covariates in a restricted sample are absorbed by the intercept.
        X = linear_design(sub, [t for t in terms if sub[t].nunique() > 1])
        fit = clustered_fit(sub[y].to_numpy(), X, sub.state.to_numpy())
        yield from contrasts(fit, sub, "DTC", label)


def plot(summary, estimates, path):
    teal, rust, ink = "#126860", "#B6532B", "#193449"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.7), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.18, h_pad=0.1)
    fig.suptitle("Therapy mix and successful community discharge", color=ink, weight="bold", size=17)

    shares = 100 * summary[BANDS].div(summary.n, axis=0).T
    shares.columns = [f"Freestanding (n={summary.n.iloc[0]})", f"Hospital unit (n={summary.n.iloc[1]})"]
    shares.index = ["0%", ">0–5%", ">5–10%", ">10–15%", ">15–20%", ">20–30%", ">30%"]
    shares.plot.barh(ax=left, color=[teal, rust], width=0.75)
    for bars in left.containers:
        left.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
    left.set_xlim(0, shares.max().max() + 8)
    left.set_title("A   Group or concurrent therapy share", loc="left", color=ink, weight="bold", pad=12)
    left.set_xlabel("Facilities within each setting (%)")
    left.legend(frameon=False, loc="lower right", fontsize=9)

    labels = {
        "linear": "Setting interaction",
        "positive_only": "Positive shares only",
        "name_check": "Stricter matching",
        "shared_curvature": "Common curvature",
        "volume_interaction": "Allow slope to vary\nwith stay volume",
        "common_volume": "Overlapping volumes",
    }
    gaps = estimates.query("outcome == 'DTC' and contrast == 'unit_minus_free'").set_index("variant")
    for i, variant in enumerate(labels):
        row = gaps.loc[variant]
        right.plot([row.ci_low, row.ci_high], [i, i], color=ink)
        right.scatter(row.coef, i, color=teal, zorder=3)
        right.text(row.coef, i - 0.18, f"{row.coef:+.2f}", ha="center", size=9, color=ink)
    right.axvline(0, color="gray", lw=1)
    right.set(yticks=range(len(labels)), yticklabels=list(labels.values()), ylim=(-0.6, len(labels)-0.4))
    right.set_title("B   Hospital unit minus freestanding slope", loc="left", color=ink, weight="bold", pad=12)
    right.set_xlabel("Difference in discharge slopes (percentage points)")
    for ax in (left, right):
        ax.invert_yaxis()
        ax.grid(axis="x", color="#E2E7E9")
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5, labelsize=9, colors=ink)
    fig.supxlabel("Slopes compare facilities 10 percentage points apart in therapy share. "
                  "Lines show 95% confidence intervals clustered by state.", color=ink, fontsize=10)
    fig.savefig(path, dpi=175)
    plt.close(fig)


def build_results(dest, batch):
    """Fit each outcome by setting, then check the discharge association in more detail."""
    cohort, members, primary = load_inputs(batch)
    terms = EXPOSURES[1:] + ADJUST + imp_terms(cohort)
    sample = shared_model_a(cohort, members, ["group10", *terms])
    check_setting(sample)

    X = linear_design(sample, terms)
    models = slope_models(sample, X)
    rows, checks = [], []
    for outcome, column in OUTCOMES.items():
        if outcome == "DTC":
            pooled, fit = models["common"], models["setting"]
        else:
            pooled = clustered_fit(sample[column], np.delete(X, 1, axis=1), sample.state)
            fit = clustered_fit(sample[column], X, sample.state)
        ref = primary.loc[(outcome, "group10")]
        np.testing.assert_allclose([pooled.params[0], pooled.bse[0]], [ref.coef, ref.se], atol=1e-8, rtol=0)
        rows.extend(contrasts(fit, sample, outcome, "linear"))
        checks.append(dict(outcome=outcome, **influence(sample, terms, fit)))

    summary = support(sample, "all", terms)
    estimates, support_table, comparisons = discharge_checks(sample, terms, models, rows, summary)
    plot(summary, estimates, dest / FILES[-1])
    tables = [support_table, estimates, pd.DataFrame(checks), comparisons]
    for file, table in zip(FILES[:-1], tables, strict=True):
        table.to_csv(dest / file, index=False, float_format="%.10g", lineterminator="\n")


def discharge_checks(discharge, terms, models, rows, summary):
    """Check overlap, volume, state-by-setting intercepts and curvature."""
    common = discharge.loc[
        discharge.tot_epsd_stay_cnt.between(summary.p10_stays.max(), summary.p90_stays.min())
    ]
    rows.extend(restricted_checks(discharge, terms, OUTCOMES["DTC"], common))
    # State-by-setting intercepts absorb the setting main effect.
    cells = pd.get_dummies(discharge.groupby(["state", "unit"]).ngroup(), dtype=float)
    controls = discharge[[t for t in terms if t != "unit"]]
    within = np.column_stack([discharge.group10, discharge.group10 * discharge.unit, controls, cells])
    separate = slope_models(discharge, within)
    for label, model in [
        ("volume_interaction", models["both"]),
        ("state_setting", separate["setting"]),
        ("state_setting_volume", separate["both"]),
    ]:
        rows.extend(contrasts(model, discharge, "DTC", label))
    rows.extend(curve_checks(discharge, models["setting"].model.exog, OUTCOMES["DTC"]))
    comparisons = pd.DataFrame([
        dict(baseline="state", **compare_slopes(models)),
        dict(baseline="state_setting", **compare_slopes(separate)),
    ])
    estimates = pd.DataFrame(rows)
    interactions = estimates.variant.eq("linear") & estimates.contrast.eq("unit_minus_free")
    estimates.loc[interactions, "p_holm_3"] = holm(estimates.loc[interactions, "p"])
    support_table = pd.concat([summary, support(common, "common_volume", terms)])
    return estimates, support_table, comparisons


if __name__ == "__main__":
    extra = [
        "src/model_a_robustness.py", "src/supplementary/check_linkage.py",
        "src/supplementary/group_share_nonlinearity.py",
    ]
    with followup(__file__, FILES, extra=extra) as (dest, batch):
        build_results(dest, batch)
