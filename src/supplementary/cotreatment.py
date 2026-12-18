"""Trace high co-treatment shares in for-profit hospital units and check discharge errors."""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import ttest_ind

from src.cohort import (
    ADJUST, EXPOSURES, OUTCOMES, clean_minutes, imp_terms, load_inputs, minute_exposures, shared_model_a,
)
from src.longitudinal import earlier_sample
from src.supplementary.period_check import PAC, earlier_cohort, shared_ids
from src.supplementary.therapy_fit import MODE, discharge_errors
from src.supplementary.volume_history import MID
from src.utils import OUTPUT, check_inputs, digest

CURRENT = Path("data/raw/pac_irf_by_provider.csv")
DTC = OUTCOMES["DTC"]


def per_stay(raw):
    """Reported discipline minutes per Medicare stay, not elapsed session time."""
    m = clean_minutes(raw).astype(float)
    d = raw[raw.SMRY_CTGRY == "PROVIDER"].set_index("PRVDR_ID")
    part = m[["COTRT_PT_MNTS", "COTRT_OT_MNTS", "COTRT_SLP_MNTS"]].copy()
    part.columns = ["pt", "ot", "slp"]
    part["co"] = part.sum(axis=1, min_count=3)
    part["total"] = m[["TOT_PT_MNTS", "TOT_OT_MNTS", "TOT_SLP_MNTS"]].sum(axis=1, min_count=3)
    stays = d.TOT_EPSD_STAY_CNT.astype(float)
    part = part.div(stays, axis=0)
    part["share"] = 100 * part.co / part.total.where(part.total > 0)
    part["pt_ot_pct"] = 100 * (part.pt + part.ot) / part.co.where(part.co > 0)
    risk = pd.to_numeric(d.BENE_AVG_RISK_SCRE.replace("*", np.nan))
    return part.assign(state=d.STATE, stays=stays, risk=risk)


def history(early_all, early, late, annual):
    units = late[late.unit == 1]
    profit = units[units.for_profit == 1]
    nine = profit[profit.cotreat5 > 1]
    trace = nine[["ccn_source", "state"]].copy()
    if len(shared_ids(early_all, nine)) != len(nine.index.intersection(early_all.index)):
        raise ValueError("Check the earlier unit identifiers")
    trace["in_model22"] = trace.index.isin(shared_ids(early, nine))
    trace["missing_mix22"] = early_all.composition_unknown.reindex(trace.index)
    rows = []
    for year, raw in annual.items():
        m = per_stay(raw)
        m = m.reindex(units.index)
        if (m.state.notna() & m.state.ne(units.state)).any():
            raise ValueError("Check provider states across years")
        panel = m.loc[nine.index].drop(columns="state")
        trace = trace.join(panel.add_suffix(f"_{year}"))
        groups = {"high_2024": nine, "crossed": nine.loc[trace.share_2022 <= 5]}
        if year == 2024:
            np.testing.assert_allclose(m.share, units.cotreat5 * 5)
            groups["other_profit"] = profit.drop(nine.index)
            groups["other_owners_high"] = units[(units.for_profit == 0) & (units.cotreat5 > 1)]
        for name, group in groups.items():
            data = m.loc[group.index].dropna(subset=["share"])
            rows.append(dict(year=year, group=name, n=len(data), above5=(data.share > 5).sum(),
                             zero=(data.co == 0).sum(), **data.median(numeric_only=True)))
    # Change just one part of each facility's ratio at a time.
    trace["share_at_2022_total"] = 100 * trace.co_2024 / trace.total_2022
    trace["share_at_2022_co"] = 100 * trace.co_2022 / trace.total_2024
    return trace, pd.DataFrame(rows)


def compare(units, controls):
    """Score each model on the same held-out units. Positive savings mean less squared error."""
    s = units.copy()
    s["group_profit"] = s.group10 * s.for_profit
    s["co_profit"] = s.cotreat5 * s.for_profit
    high = s[(s.for_profit == 1) & (s.cotreat5 > 1)]
    errors = pd.DataFrame(index=s.index)
    for name, extra in [
        ("common", []),
        ("co_interaction", ["co_profit"]),
        ("both", ["group_profit", "co_profit"]),
    ]:
        _, _, e = discharge_errors(s, controls, MODE + extra)
        errors["base"] = e["base"]
        errors[name] = e["mode"]
    errors = errors.dropna()
    savings = errors.base.pow(2) - errors.both.pow(2)
    selected = errors.index.intersection(high.index)
    rmse = np.sqrt(errors.pow(2).mean()).add_prefix("rmse_")
    return dict(units=len(s), profit=int(s.for_profit.sum()), high=len(high), scored=len(errors),
                high_scored=len(selected), high_below_base=(errors.loc[selected, "base"] < 0).sum(),
                high_improved=(savings.loc[selected] > 0).sum(),
                high_savings=savings.loc[selected].sum(), total_savings=savings.sum(), **rmse)


def stable_controls(co, group, limit):
    """Require all three years and bound the full range of both mode shares in pp."""
    stable = co.max(axis=1) <= 5
    for share in (co, group):
        spread = share.max(axis=1) - share.min(axis=1)
        stable &= share.notna().all(axis=1) & (spread <= limit)
    return co.index[stable]


def comparison_pool(before, after, raw23):
    """Require the same for-profit unit, observed rates and all three years of therapy data."""
    keys = shared_ids(before, after)
    a, b = before.loc[keys], after.loc[keys]
    eligible = (a.unit == 1) & (a.for_profit == 1) & (b.for_profit == 1)
    fields = ["age", "risk", "log_stays", DTC, "group10", "cotreat5"]
    a = a[eligible & b[DTC].notna()].dropna(subset=fields)
    state = raw23[raw23.SMRY_CTGRY == "PROVIDER"].set_index("PRVDR_ID").STATE
    middle = minute_exposures(raw23).reindex(a.index)
    same_state = state.reindex(a.index).eq(a.state)
    observed = middle[MODE].notna().all(axis=1) & b.loc[a.index, MODE].notna().all(axis=1)
    a = a[same_state & observed]
    b, middle = b.loc[a.index], middle.loc[a.index]
    co = pd.DataFrame({2022: a.cotreat5, 2023: middle.cotreat5, 2024: b.cotreat5}) * 5
    group = pd.DataFrame({2022: a.group10, 2023: middle.group10, 2024: b.group10}) * 10
    return a[fields].astype(float), co, group


def discharge_changes(before, after, trace, complete, raw23):
    """Compare the six previously identified units with stable for-profit units."""
    baseline, co, group = comparison_pool(before, after, raw23)
    cases = trace.index[trace.share_2022 <= 5]
    rising = (co[2022] < co[2023]) & (co[2023] < co[2024]) & (co[2024] > 5)
    if not cases.isin(co.index[rising]).all():
        raise ValueError("Check the linked records for units crossing 5%")

    controls = stable_controls(co, group, 1)
    # Standardize baseline features only. A control can be used for more than one case.
    scaled = baseline / baseline.std()
    matches = []
    for unit in cases:
        distance = (scaled.loc[controls] - scaled.loc[unit]).pow(2).sum(axis=1)
        matches.append(distance.nsmallest(3).index.tolist())

    change = after.loc[baseline.index, DTC] - baseline[DTC]
    detail = co.loc[cases].add_prefix("co_")
    detail["dtc_2022"] = baseline[DTC]
    detail["dtc_2024"] = after[DTC]
    detail["change"] = change
    detail["controls"] = [",".join(ids) for ids in matches]
    detail["control_change"] = [change.loc[ids].mean() for ids in matches]
    detail["gap"] = detail.change - detail.control_change
    detail["in_model_a_both"] = cases.isin(complete)

    rows = []
    positive = co.index[co[2022] > 0]
    for label, target, peers in [
        ("stable_1pp", cases, controls),
        ("stable_0.5pp", cases, stable_controls(co, group, 0.5)),
        ("stable_2pp", cases, stable_controls(co, group, 2)),
        ("positive_baseline", cases.intersection(positive), controls.intersection(positive)),
        ("model_a_both", cases.intersection(complete), controls.intersection(complete)),
        ("nearest_three", cases, pd.Index([i for ids in matches for i in ids])),
    ]:
        x, z = change.loc[target], change.loc[peers]
        row = dict(comparison=label, gap=x.mean() - z.mean(), max_control_co22=co.loc[peers, 2022].max())
        if label == "stable_1pp":
            row["ci_low"], row["ci_high"] = ttest_ind(x, z, equal_var=False).confidence_interval()
            row["case_spearman"] = (detail.co_2024 - detail.co_2022).corr(detail.change, method="spearman")
        for name, index in [("case", target), ("control", peers)]:
            values = dict(n=index.nunique(), declines=change.loc[index.unique()].lt(0).sum(),
                          co22=co.loc[index, 2022].mean(), co24=co.loc[index, 2024].mean(),
                          group22=group.loc[index, 2022].mean(), age=baseline.loc[index].age.mean(),
                          risk=baseline.loc[index].risk.mean(), stays=before.loc[index].tot_epsd_stay_cnt.mean(),
                          dtc22=baseline.loc[index, DTC].mean(), dtc24=after.loc[index, DTC].mean(),
                          change=change.loc[index].mean())
            row.update({f"{name}_{key}": value for key, value in values.items()})
        rows.append(row)
    return detail, pd.DataFrame(rows), controls


def unit_profiles(before, after, annual, cases):
    """Keep individual records local. Conditions come from two releases, not annual claims."""
    fields = {
        "TOT_EPSD_STAY_CNT": "stays", "BENE_DSTNCT_CNT": "people",
        "BENE_AVG_AGE": "age", "BENE_AVG_RISK_SCRE": "risk", "BENE_DUAL_PCT": "dual_pct",
        "BENE_CC_PH_STROKE_TIA_V2_PCT": "stroke_tia_pct", "PRMRY_DX_CIRCSYSTM_PCT": "circulatory_pct",
    }
    parts = []
    for year, raw in annual.items():
        providers = raw[raw.SMRY_CTGRY == "PROVIDER"].set_index("PRVDR_ID")
        # Preserve the original suppression markers in the private file.
        part = providers.loc[cases, list(fields)].rename(columns=fields)
        parts.append(part.add_suffix(f"_{year}"))
    profile = pd.concat(parts, axis=1).rename_axis("ccn")
    for year, data in [(2022, before.loc[cases]), (2024, after.loc[cases])]:
        profile[f"dtc_eligible_{year}"] = data.i_019_02_dtc_volume
        profile[f"observed_{year}"] = data.i_019_02_dtc_obs_rate
        profile[f"standardized_{year}"] = data[DTC]
        profile[f"suppressed_{year}"] = data.dx_n_suppressed_cells
        profile[f"unavailable_{year}"] = data.dx_n_unavailable_cells
        profile[f"hip_fracture_pct_{year}"] = data.dx_pct_hip_or_femur_fracture
        # Model A substitutes five for small counts. Leave unavailable totals missing.
        for fill in (1, 5, 10):
            stroke = data.dx_n_stroke + (fill - 5) * data.dx_supp_stroke
            total = data.dx_n_total + (fill - 5) * data.dx_n_suppressed_cells
            profile[f"stroke_pct_fill{fill}_{year}"] = 100 * stroke / total
    profile["observed_change"] = profile.observed_2024 - profile.observed_2022
    profile["standardized_change"] = profile.standardized_2024 - profile.standardized_2022
    return profile


def mix_benchmarks(before, after, cases, controls):
    """Learn how discharge changed in stable controls, holding all six units out."""
    basic = ["log_stays", "age", "risk"]
    social = ["dual10", "rural10", "dual_suppressed", "rural_suppressed"]
    impairments = imp_terms(before)
    cols = [DTC, *basic, *social, *impairments]
    ids = cases.append(controls)
    delta = after.loc[ids, cols].astype(float) - before.loc[ids, cols].astype(float)
    delta["baseline"] = before.loc[ids, DTC].astype(float)
    delta["intercept"] = 1.0
    complete = delta.dropna(subset=impairments).index
    rows = []
    predictions = pd.DataFrame(index=cases)
    for label, sample, terms in [
        ("mean", ids, []),
        ("volume", ids, ["log_stays"]),
        ("age_risk", ids, ["age", "risk"]),
        ("combined", ids, basic),
        ("social", ids, basic + social),
        ("baseline", ids, ["baseline"]),
        ("baseline_combined", ids, ["baseline"] + basic),
        ("complete_mean", complete, []),
        ("complete_combined", complete, basic),
        ("complete_impairments", complete, basic + impairments),
    ]:
        train = controls.intersection(sample)
        test = cases.intersection(sample)
        X = delta[["intercept", *terms]]
        model = sm.OLS(delta.loc[train, DTC], X.loc[train]).fit()
        pred = model.predict(X.loc[test])
        predictions[label] = pred
        actual = delta.loc[test, DTC]
        down = actual < 0
        errors = model.get_influence().resid_press
        rows.append(dict(model=label, cases=len(test), controls=len(train),
                         control_loo_rmse=np.sqrt(np.mean(errors ** 2)),
                         actual=actual.mean(), predicted=pred.mean(), gap=(actual - pred).mean(),
                         actual_down=actual[down].mean(), predicted_down=pred[down].mean(),
                         actual_up=actual[~down].mean(), predicted_up=pred[~down].mean()))
    return predictions, pd.DataFrame(rows)


def main():
    check_inputs()
    if digest(MID) != "0524e65fab86026b1eac2110f7f5d9be2b8d82ae9c86c24a0217222d1185e421":
        raise ValueError("Check the FY 2023 utilization file")
    cohort, members, _ = load_inputs()
    controls = ADJUST + imp_terms(cohort)
    late = shared_model_a(cohort, members, EXPOSURES + controls)
    early_all = earlier_cohort()
    early = earlier_sample(early_all, EXPOSURES + controls)
    annual = {year: pd.read_csv(path, dtype=str) for year, path in [(2022, PAC), (2023, MID), (2024, CURRENT)]}
    trace, minutes = history(early_all, early, late, annual)

    ids = shared_ids(early, late)
    detail, changes, stable = discharge_changes(early_all, cohort, trace, ids, annual[2023])
    profiles = unit_profiles(early_all, cohort, annual, detail.index)
    predictions, benchmarks = mix_benchmarks(early_all, cohort, detail.index, stable)
    rows = []
    for year, sample, all_rows in [(2022, early, early_all), (2024, late, cohort)]:
        units = sample[sample.unit == 1]
        high = (units.for_profit == 1) & (units.cotreat5 > 1)
        broader = all_rows[all_rows.unit == 1].dropna(subset=["state", DTC, *ADJUST, *EXPOSURES])
        for label, group, adjust in [
            ("full", units, controls),
            ("omit_high_profit", units[~high], controls),
            ("matched", units[units.index.isin(ids)], controls),
            ("no_impairments", units, ADJUST),
            ("broader", broader, ADJUST),
        ]:
            rows.append(dict(year=year, sample=label, **compare(group, adjust)))
    trace.to_csv(OUTPUT / "cotreatment_private.csv")
    detail.to_csv(OUTPUT / "cotreatment_pairs_private.csv", float_format="%.10g")
    profiles = profiles.join(predictions.add_prefix("pred_"))
    profiles.to_csv(OUTPUT / "cotreatment_mix_private.csv", float_format="%.10g")
    benchmarks.to_csv(OUTPUT / "cotreatment_mix.csv", index=False, float_format="%.10g")
    changes.to_csv(OUTPUT / "cotreatment_changes.csv", index=False, float_format="%.10g")
    minutes.to_csv(OUTPUT / "cotreatment_minutes.csv", index=False, float_format="%.10g")
    pd.DataFrame(rows).to_csv(OUTPUT / "cotreatment_errors.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()
