"""Repeat Model A in FY 2022 and relate paired changes in therapy mix to both quality rates."""
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

from src._infra.results import followup, load_inputs, shared_model_a
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms
from src.regression import adjusted_pvalues, design, fit
from src.setting_heterogeneity import check_setting
from src.supplementary.certification_sensitivity import deleted_slopes
from src.supplementary.period_check import ARCHIVE, PAC, check_pairs, earlier_cohort, shared_ids
from src.supplementary.volume_history import GENERAL, certification

RATES = {key: OUTCOMES[key] for key in ("DTC", "RSRR")}
FILES = ["period_models.csv", "first_differences.csv", "change_support.csv", "slope_changes.csv"]
PRIVATE = "paired_cohort_private.csv"
FIGURE = "longitudinal.png"


def earlier_sample(data, terms):
    if not data.index.is_unique or data.index.hasnans or data.ccn_source.dropna().duplicated().any():
        raise ValueError("Expected one row per facility")
    sample = data.dropna(subset=["state", *terms, OUTCOMES["DTC"]])
    for y in [OUTCOMES["RSRR"], OUTCOMES["PAY"]]:
        if not sample.index.equals(data.dropna(subset=["state", *terms, y]).index):
            raise ValueError("Model A outcome samples differ. Revisit the paired analysis.")
    check_setting(sample)
    return sample


def differences(before, after, terms):
    check_pairs(before, after)
    cols = terms + list(RATES.values())
    # Cast first so binary indicators can change in either direction.
    delta = after[cols].astype(float) - before[cols].astype(float)
    if not np.isfinite(delta.to_numpy()).all():
        raise ValueError("Missing or nonfinite paired measurement")
    return delta.drop(columns="unit").assign(state=before.state)


def slopes(s, terms, outcomes, state_fe=True):
    rows = []
    for outcome, y in outcomes.items():
        table = fit(s, y, terms, state_fe=state_fe)
        rows.append(table.loc[EXPOSURES].assign(outcome=outcome, n=len(s), clusters=s.state.nunique()))
    return pd.concat(rows).reset_index()


def support(a, delta, terms):
    # Share of adjusted exposure variation, independent of either outcome.
    x, _ = design(delta, [k for k in terms if k != "group10"], False)
    resid = delta.group10 - x @ np.linalg.lstsq(x, delta.group10, rcond=None)[0]
    change = 10 * delta.group10
    for name, keep in [("all", a.unit.notna()), ("freestanding", a.unit.eq(0)),
                       ("hospital_unit", a.unit.eq(1)), ("at_least_10pp", change.abs().ge(10))]:
        v = change[keep]
        yield dict(sample=name, n=len(v), median_change_pp=v.median(), median_abs_pp=v.abs().median(),
                   abs_ge1=int(v.abs().ge(1).sum()), abs_ge5=int(v.abs().ge(5).sum()),
                   up_ge10=int(v.ge(10).sum()), down_ge10=int(v.le(-10).sum()),
                   variation_fraction=resid[keep].pow(2).sum() / resid.pow(2).sum())


def change_models(a, b, delta, terms):
    with ZipFile(ARCHIVE) as archive:
        with archive.open("Inpatient_Rehabilitation_Facility-General_Information_Sep2024.csv") as f:
            old = a.ccn_source.map(certification(f))
    current = b.ccn_source.map(certification(GENERAL))
    prior = old.eq(current) & old.lt("2021-10-01")
    ratio = b.tot_epsd_stay_cnt / a.tot_epsd_stay_cnt
    # An intercept allows a common time shift. State indicators allow state-specific shifts.
    for name, sample in [
        ("adjusted", delta),
        ("therapy_only", delta),
        ("state_shifts", delta),
        ("prior_certification", delta.loc[prior]),
        ("within_twofold", delta.loc[ratio.between(0.5, 2)]),
        ("stable_ownership", delta.loc[delta[["for_profit", "physician", "government"]].eq(0).all(axis=1)]),
        ("under_10pp", delta.loc[delta.group10.abs().lt(1)]),
    ]:
        controls = EXPOSURES if name == "therapy_only" else terms
        varying = [k for k in controls if sample[k].nunique() > 1]
        result = slopes(sample, varying, RATES, state_fe=name == "state_shifts")
        if name == "adjusted":
            result["q_bh_8"] = adjusted_pvalues(result.p, "fdr_bh")
        yield result.assign(variant=name)


def compare_years(a, b, terms, yearly):
    """Paired jackknife for the two cross-sectional slope differences on shared IDs."""
    states = sorted(a.state.unique())
    g = len(states)
    diff = deleted_slopes(b, terms, states) - deleted_slopes(a, terms, states)
    se = np.sqrt((g - 1) / g * ((diff - diff.mean(axis=0)) ** 2).sum(axis=0))
    shared = yearly.query("sample == 'shared' and term == 'group10'").set_index(["fy", "outcome"])
    for outcome, error in zip(RATES, se, strict=True):
        gap = shared.loc[(2024, outcome), "coef"] - shared.loc[(2022, outcome), "coef"]
        half = t.ppf(0.975, g - 1) * error
        yield dict(outcome=outcome, n=len(a), clusters=g, slope_change=gap, se=error,
                   ci_low=gap - half, ci_high=gap + half)


def plot(yearly, changes, path):
    from matplotlib.figure import Figure

    ink, teal, rust = "#17364A", "#096D64", "#AE492E"
    fig = Figure(figsize=(12, 5.5))
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.232, right=0.965, top=0.695, bottom=0.205, wspace=0.16)
    fig.text(0.033, 0.91, "Therapy mix across facilities and over time", color=ink, size=18, weight="bold")
    fig.text(0.033, 0.838, "Adjusted rate difference per 10 percentage points of group or concurrent therapy"
             "   ·   Pointwise 95% intervals", size=11, color=ink)
    annual = yearly.query("term == 'group10'").sort_values(["sample", "fy"])
    paired = changes.query("term == 'group10' and variant == 'adjusted'")
    labels = ["FY 2022   ·   825 facilities", "FY 2024   ·   938 facilities",
              "FY 2022   ·   748 matched", "FY 2024   ·   748 matched", "Change within 748 facilities"]
    for ax, (outcome, title) in zip(axes, [("DTC", "Community discharge"),
                                         ("RSRR", "Potentially preventable readmission")], strict=True):
        rows = pd.concat([annual, paired]).query("outcome == @outcome")
        ax.set_title(title, color=ink, size=12, weight="bold", loc="left", pad=12)
        ax.axvline(0, color="#8796A0", lw=1)
        ax.axhspan(3.58, 4.51, color="#FCF1E9", zorder=-2)
        ax.axhline(1.5, color="#D8E1E7", lw=1)
        for i, row in enumerate(rows.itertuples()):
            color = rust if i == 4 else teal
            ax.plot([row.ci_low, row.ci_high], [i, i], lw=1.8, color=color)
            ax.scatter(row.coef, i, s=38, color=color, zorder=3)
            ax.text(row.coef, i-0.21, f"{row.coef:+.3f}", color=color, ha="center", size=9)
        ax.set(ylim=(4.52, -0.58), yticks=range(5), yticklabels=labels if ax is axes[0] else [],
               xlabel="Percentage points")
        ax.margins(x=0.07)
        ax.tick_params(length=0, pad=8, labelsize=10, colors=ink)
        ax.spines[:].set_visible(False)
        ax.xaxis.label.set_color(ink)
    fig.text(0.033, 0.055, "The first four rows compare facilities within a year. The last row relates"
             " changes in therapy share to changes in each rate.", size=10, color=ink)
    fig.savefig(path, dpi=150)


def build_results(dest, batch):
    recent, members, primary = load_inputs(batch)
    terms = EXPOSURES + ADJUST + imp_terms(recent)
    early = earlier_sample(earlier_cohort(), terms)
    late = shared_model_a(recent, members, terms)
    check_setting(late)
    ids = shared_ids(early, late)
    if (len(early), len(late), len(ids)) != (825, 938, 748):
        raise ValueError("Recheck cohort and matched sample sizes")
    before, after = early.loc[ids], late.loc[ids]
    delta = differences(before, after, terms)
    # First compare facilities within each year, then compare changes within each pair.
    annual = []
    for year, full in [(2022, early), (2024, late)]:
        for label, sample in [("full", full), ("shared", full.loc[ids])]:
            estimates = slopes(sample, terms, OUTCOMES)
            estimates["q_bh_12"] = adjusted_pvalues(estimates.p, "fdr_bh")
            annual.append(estimates.assign(fy=year, sample=label))
    yearly = pd.concat(annual, ignore_index=True)
    baseline = yearly.query("fy == 2024 and sample == 'full'").set_index(["outcome", "term"])
    cols = ["coef", "se", "ci_low", "ci_high", "p", "q_bh_12"]
    ref = primary.rename(columns={"q_bh_primary_12": "q_bh_12"})
    np.testing.assert_allclose(baseline.loc[ref.index, cols], ref[cols], atol=1e-8, rtol=0)

    diff_terms = [k for k in terms if k != "unit"]
    changes = pd.concat(change_models(before, after, delta, diff_terms), ignore_index=True)
    counts = pd.DataFrame(support(before, delta, diff_terms))
    comparison = pd.DataFrame(compare_years(before, after, terms, yearly))
    for name, table in zip(FILES, [yearly, changes, counts, comparison], strict=True):
        table.to_csv(dest / name, index=False, float_format="%.10g", lineterminator="\n")

    plot(yearly, changes, dest / FIGURE)
    cols = ["ccn_source", "state", *terms, *RATES.values(), "tot_epsd_stay_cnt"]
    panel = pd.concat({2022: before[cols], 2024: after[cols]}, names=["fy", "ccn"])
    panel.to_csv(dest / PRIVATE, lineterminator="\n")


if __name__ == "__main__":
    extra = [ARCHIVE, PAC, GENERAL, "src/supplementary/period_check.py", "src/setting_heterogeneity.py",
             "src/supplementary/volume_history.py", "src/supplementary/certification_sensitivity.py"]
    with followup(__file__, [*FILES, FIGURE, PRIVATE], extra=extra) as (dest, batch):
        build_results(dest, batch)
