"""Explore whether Model A's group/concurrent slope differs by facility setting."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from check_linkage import ccn, norm
from group_share_nonlinearity import MODEL, basis, clustered_fit
from irf_common import design, holm, imp_terms
from mode_mix_io import followup, load_inputs, load_outcome_sample
from mode_mix_post_audit import ADJUST, EXPOSURES, OUTCOMES
from model_a_robustness import linkage_samples

FILES = ["setting_support.csv", "setting_contrasts.csv", "setting_influence.csv", "setting_heterogeneity.png"]
SETTINGS = ["freestanding", "hospital_unit"]
BANDS = ["zero", "to5", "to10", "to15", "to20", "to30", "above30"]


def check_setting(s):
    """Verify the step 01 indicator against original IRF certification numbers."""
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


def contrasts(fit, s, outcome, variant, free, difference, change=10):
    """Estimate both slopes and their difference with the full joint covariance."""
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


def influence(s, terms, fit):
    """Ranges for the full-sample interaction. No facility identifiers are exported."""
    X = fit.model.exog
    inv = np.linalg.pinv(X)
    remain = 1 - np.sum(X * inv.T, axis=1)
    valid = remain > 1e-10
    deleted = fit.params[1] - inv[1, valid] * fit.resid[valid] / remain[valid]
    states = {}
    for state in s.state.unique():
        keep = s.state.ne(state)
        matrix = linear_design(s.loc[keep], terms)
        beta, _, rank, _ = np.linalg.lstsq(matrix, fit.model.endog[keep], rcond=None)
        if rank != matrix.shape[1]:
            raise ValueError(f"Rank loss after removing {state}")
        states[state] = beta[1]
    return {
        "facility_deletions": int(valid.sum()),
        "facility_min": deleted.min(),
        "facility_max": deleted.max(),
        "state_deletions": len(states),
        "state_min": min(states.values()),
        "state_max": max(states.values()),
    }


def discharge_checks(s, terms, y, common):
    names = pd.read_csv("data/raw/irf_general_information.csv", dtype=str, keep_default_na=False)
    providers = norm(names["Provider Name"])
    providers.index = ccn(names["CMS Certification Number (CCN)"])
    matched = linkage_samples(s, providers)["exclude_zero_overlap_crosswalk"]
    for label, sub in [
        ("positive_only", s.loc[s.group10.gt(0)]),
        ("through20", s.loc[s.group10.le(2)]),
        ("through10", s.loc[s.group10.le(1)]),
        ("name_check", matched),
        ("common_volume", common),
    ]:
        if sub.unit.nunique() != 2:
            raise ValueError(f"Both settings required for {label}")
        # Constant covariates in a restricted sample are absorbed by the intercept.
        X = linear_design(sub, [t for t in terms if sub[t].nunique() > 1])
        fit = clustered_fit(sub[y].to_numpy(), X, sub.state.to_numpy())
        yield from contrasts(fit, sub, "DTC", label, *np.eye(2, X.shape[1]))

    # Compare slopes at the same log volume, or allow common curvature in both settings.
    X = linear_design(s, terms)
    curve = basis(10 * s.group10.to_numpy())
    volume = s.group10 * (s.log_stays - np.log(300)) / np.log(2)
    values, states = s[y].to_numpy(), s.state.to_numpy()
    # A separate intercept for each observed state/setting pair absorbs the unit main effect.
    cells = pd.get_dummies(s.groupby(["state", "unit"]).ngroup(), dtype=float)
    controls = s[[t for t in terms if t != "unit"]]
    within = np.column_stack([X[:, :2], controls, cells])
    for label, matrix in [
        ("volume_interaction", np.column_stack([X, volume])),
        ("state_setting", within),
        ("state_setting_volume", np.column_stack([within, volume])),
    ]:
        fit = clustered_fit(values, matrix, states)
        yield from contrasts(fit, s, "DTC", label, *np.eye(2, matrix.shape[1]))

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


def plot(summary, estimates, path):
    teal, rust, ink = "#126860", "#B6532B", "#193449"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.7))
    fig.subplots_adjust(left=0.083, right=0.97, bottom=0.215, top=0.73, wspace=0.72)
    fig.text(
        0.022, 0.915, "Therapy mix and successful community discharge", color=ink, fontsize=18, weight="bold"
    )
    fig.text(
        0.022,
        0.855,
        "Group or concurrent therapy as a share of all recorded therapy minutes",
        color=ink,
        fontsize=11,
    )
    left.set_title("A   Therapy share by setting", loc="left", weight="bold", color=ink, pad=31)
    y = np.arange(len(BANDS))
    for i, (color, setting) in enumerate([(teal, "Freestanding"), (rust, "Hospital unit")]):
        row = summary.iloc[i]
        pct = row[BANDS].to_numpy(float) * 100 / row.n
        bars = left.barh(y + (i - 0.5) * 0.34, pct, height=0.29, color=color, label=f"{setting}  (n={row.n})")
        left.bar_label(bars, fmt="%.1f", padding=3, fontsize=8, color=ink)
    left.legend(
        frameon=False,
        ncol=2,
        loc="lower left",
        bbox_to_anchor=(0, 1.01),
        borderaxespad=0,
        fontsize=9,
        columnspacing=1,
        handlelength=1,
    )
    left.set(
        yticks=y,
        yticklabels=["0%", ">0–5%", ">5–10%", ">10–15%", ">15–20%", ">20–30%", ">30%"],
        xlim=(0, max(60, 8 + 100 * summary[BANDS].div(summary.n, axis=0).max().max())),
        ylim=(6.6, -0.6),
        xlabel="Facilities within each setting (%)",
    )

    right.set_title("B   Difference in discharge slopes", loc="left", weight="bold", color=ink, pad=31)
    right.text(
        0,
        1.04,
        "Hospital unit minus freestanding   ·   95% CI",
        transform=right.transAxes,
        fontsize=10,
        color=ink,
    )
    labels = {
        "linear": "Setting interaction",
        "positive_only": "Positive shares only",
        "name_check": "Stricter matching",
        "shared_curvature": "Common curvature",
        "volume_interaction": "Allow slope to vary\nwith stay volume",
        "common_volume": "Overlapping volumes",
    }
    diffs = estimates.loc[estimates.outcome.eq("DTC") & estimates.contrast.eq("unit_minus_free")]
    rows = diffs.set_index("variant").loc[list(labels)]
    right.axvline(0, lw=1, color="#73818B")
    for j, r in enumerate(rows.itertuples()):
        color = teal if j == 0 else ink
        right.plot([r.ci_low, r.ci_high], [j, j], lw=1.7, color=color)
        right.scatter(r.coef, j, s=42, color=color, zorder=3)
        right.text(r.coef, j - 0.2, f"{r.coef:+.2f}", ha="center", color=color, fontsize=9)
    right.set(
        yticks=range(len(rows)),
        yticklabels=list(labels.values()),
        ylim=(5.55, -0.65),
        xlim=(min(-3.5, rows.ci_low.min() - 0.2), max(1.1, rows.ci_high.max() + 0.2)),
        xlabel="Difference (percentage points)",
    )
    for ax in [left, right]:
        ax.grid(axis="x", color="#E2E7E9", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5, labelsize=9, colors=ink)
        ax.xaxis.label.set_color(ink)
        ax.xaxis.labelpad = 10
    fig.text(
        0.022,
        0.04,
        "Each slope describes a 10-percentage-point difference in therapy share. "
        "Intervals account for clustering by state.",
        color=ink,
        fontsize=10,
    )
    fig.savefig(path, dpi=175)
    plt.close(fig)


def build_results(dest, batch):
    cohort, members, primary = load_inputs(batch)
    terms = [t for t in EXPOSURES if t != "group10"] + ADJUST + imp_terms(cohort)
    discharge = load_outcome_sample(cohort, members, MODEL, "DTC")
    check_setting(discharge)
    rows, checks = [], []
    for outcome, y in OUTCOMES.items():
        s = load_outcome_sample(cohort, members, MODEL, outcome)
        eligible = cohort.dropna(subset=[y, "state", "group10", *terms])
        if set(s.index) != set(eligible.index) or set(s.unit) != {0, 1}:
            raise ValueError(f"Unexpected Model A membership or setting for {outcome}")
        if set(s.index) != set(discharge.index):
            raise ValueError("Setting summaries require common membership across outcomes")
        X = linear_design(s, terms)
        values, states = s[y].to_numpy(), s.state.to_numpy()
        pooled = clustered_fit(values, np.delete(X, 1, axis=1), states)
        ref = primary.loc[(outcome, "group10")]
        if (
            ref.model != MODEL
            or ref.n != len(s)
            or ref.clusters != s.state.nunique()
            or not np.allclose([pooled.params[0], pooled.bse[0]], [ref.coef, ref.se], atol=1e-8, rtol=0)
        ):
            raise ValueError(f"Could not reproduce Model A for {outcome}")
        fit = clustered_fit(values, X, states)
        rows.extend(contrasts(fit, s, outcome, "linear", *np.eye(2, X.shape[1])))
        checks.append(dict(outcome=outcome, **influence(s, terms, fit)))

    summary = support(discharge, "all", terms)
    common = discharge.loc[
        discharge.tot_epsd_stay_cnt.between(summary.p10_stays.max(), summary.p90_stays.min())
    ]
    rows.extend(discharge_checks(discharge, terms, OUTCOMES["DTC"], common))
    estimates = pd.DataFrame(rows)
    interactions = estimates.variant.eq("linear") & estimates.contrast.eq("unit_minus_free")
    if interactions.sum() != 3:
        raise ValueError("Expected three linear interaction tests")
    estimates.loc[interactions, "p_holm_3"] = holm(estimates.loc[interactions, "p"])
    plot(summary, estimates, dest / FILES[-1])
    tables = [pd.concat([summary, support(common, "common_volume", terms)]), estimates, pd.DataFrame(checks)]
    for file, table in zip(FILES[:-1], tables, strict=True):
        table.to_csv(dest / file, index=False, float_format="%.10g", lineterminator="\n")


if __name__ == "__main__":
    extra = ["src/group_share_nonlinearity.py", "src/check_linkage.py", "src/model_a_robustness.py"]
    with followup(__file__, FILES, extra=extra) as (dest, batch):
        build_results(dest, batch)
