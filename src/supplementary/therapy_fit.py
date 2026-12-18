"""Compare the extra variation explained by therapy mode and discipline."""

import argparse

import numpy as np
import pandas as pd

from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms, load_inputs, shared_model_a
from src.longitudinal import RATES, differences, earlier_sample
from src.regression import clustered_fit, design, fit
from src.supplementary.period_check import earlier_cohort, shared_ids
from src.utils import OUTPUT

MODE = ["group10", "cotreat5"]
DISCIPLINE = ["pt5", "slp5"]
FACILITY = ["unit", "for_profit", "government", "physician", "log_stays"]


def residuals(sample, terms, columns, state_fe=True):
    """Fit the same predictors to each column by ordinary least squares."""
    X, _ = design(sample, terms, state_fe)
    y = sample[columns].to_numpy(float)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return y - X @ beta


def r2(sample, terms, changes=False):
    outcomes = RATES if changes else OUTCOMES
    columns = list(outcomes.values())
    errors = residuals(sample, terms, columns, state_fe=not changes)
    total = sample[columns].var(ddof=0).to_numpy()
    return pd.Series(1 - (errors ** 2).mean(axis=0) / total, index=outcomes.keys())


def compare(sample, controls, label, changes=False):
    """Use identical rows in all four models. Each block enters last in turn."""
    base = r2(sample, controls, changes)
    mode = r2(sample, controls + MODE, changes)
    discipline = r2(sample, controls + DISCIPLINE, changes)
    full = r2(sample, controls + EXPOSURES, changes)
    return pd.DataFrame({
        "sample": label, "n": len(sample), "base_r2": base, "full_r2": full,
        "joint_gain": full - base, "mode_last": full - discipline,
        "discipline_last": full - mode, "gap": mode - discipline,
    }).rename_axis("outcome").reset_index()


def settings(sample):
    yield "freestanding", sample.loc[sample.unit == 0]
    yield "hospital_unit", sample.loc[sample.unit == 1]


def annual(sample):
    controls = ADJUST + imp_terms(sample)
    full = compare(sample, controls, "full")
    tables = [full, compare(sample, FACILITY, "facility_only"),
              compare(sample, ADJUST, "without_impairments")]
    for label, subset in settings(sample):
        tables.append(compare(subset, [x for x in controls if x != "unit"], label))

    # The difference between the two last-entry gains cancels the full model.
    gaps = []
    for state in sample.state.unique():
        kept = sample.loc[sample.state != state]
        gaps.append(r2(kept, controls + MODE) - r2(kept, controls + DISCIPLINE))
    gaps = pd.DataFrame(gaps)
    full["gap_min_omit_state"] = gaps.min().to_numpy()
    full["gap_max_omit_state"] = gaps.max().to_numpy()
    return pd.concat(tables, ignore_index=True)


def share_details(sample, label):
    """Express each fitted slope per residual SD of that therapy share."""
    controls = [x for x in ADJUST if x != "unit" or label == "full"]
    terms = EXPOSURES + controls + imp_terms(sample)
    models = {key: fit(sample, y, terms) for key, y in OUTCOMES.items()}
    rows = []
    for term, scale in [("group10", 10), ("cotreat5", 5), ("pt5", 5), ("slp5", 5)]:
        others = [x for x in EXPOSURES if x != term]
        before = residuals(sample, controls + others, [term]).std()
        sd = residuals(sample, controls + others + imp_terms(sample), [term]).std()
        for outcome, column in OUTCOMES.items():
            estimate = models[outcome].loc[term]
            difference = estimate.coef * sd
            # For one predictor, the drop in R² is (slope × residual SD / outcome SD)².
            rows.append({
                "sample": label, "n": len(sample), "outcome": outcome, "term": term,
                "raw_sd_pp": sample[term].std(ddof=0) * scale, "residual_sd_pp": sd * scale,
                "impairment_partial_r2": 1 - (sd / before) ** 2, "coef": estimate.coef,
                "difference": difference, "ci_low": estimate.ci_low * sd, "ci_high": estimate.ci_high * sd,
                "unique_gain": difference ** 2 / sample[column].var(ddof=0),
            })
    return pd.DataFrame(rows)


def discharge_errors(sample, controls, mode_terms):
    """Compare predictions for the same held-out facilities with and without mode."""
    y = sample[OUTCOMES["DTC"]]
    terms = [x for x in controls + DISCIPLINE if sample[x].nunique() > 1]
    X, _ = design(sample, terms, True)
    base = clustered_fit(y, X, sample.state)
    mode = sample[mode_terms]
    full = clustered_fit(y, np.column_stack([X, mode]), sample.state)

    # A state represented by one facility has no remaining baseline when it is held out.
    h0 = base.get_influence().hat_matrix_diag
    h1 = full.get_influence().hat_matrix_diag
    keep = (1 - h0 > 1e-10) & (1 - h1 > 1e-10)

    errors = pd.DataFrame({
        "base": base.resid[keep] / (1 - h0[keep]),
        "mode": full.resid[keep] / (1 - h1[keep]),
    }, index=sample.index[keep])
    return base, full, errors


def discharge_check(sample, controls, mode_terms):
    base, full, errors = discharge_errors(sample, controls, mode_terms)
    rmse = np.sqrt(errors.pow(2).mean())
    row = dict(n=len(sample), scored=len(errors), mode_gain=full.rsquared - base.rsquared,
               rmse_base=rmse.base, rmse_mode=rmse["mode"])
    intervals = full.conf_int()
    for i, name in enumerate(mode_terms, start=len(base.params)):
        row[name] = full.params[i]
        row[name + "_low"], row[name + "_high"] = intervals[i]
    return row


def discharge_by_setting(sample):
    """Refit both therapy modes within each setting, allowing other slopes to differ."""
    rows = []
    controls = [x for x in ADJUST + imp_terms(sample) if x != "unit"]
    for setting, subset in settings(sample):
        s = subset.copy()
        volume = np.log2(s.tot_epsd_stay_cnt / 300)
        s = s.assign(group_volume=s.group10 * volume, co_volume=s.cotreat5 * volume,
                     group_profit=s.group10 * s.for_profit, co_profit=s.cotreat5 * s.for_profit)
        ownership = MODE + ["group_profit", "co_profit"]
        for variant, data, adjust, mode_terms in [
            ("full", s, controls, MODE),
            ("group_only", s, controls, ["group10"]),
            ("cotreat_only", s, controls, ["cotreat5"]),
            ("no_patient_mix", s, FACILITY, MODE),
            ("no_volume", s, [x for x in controls if x != "log_stays"], MODE),
            ("positive", s[s.group10 > 0], controls, MODE),
            ("through10", s[s.group10 <= 1], controls, MODE),
            ("volume_slopes", s, controls, MODE + ["group_volume", "co_volume"]),
            ("ownership_slopes", s, controls, ownership),
            ("cotreat_through5", s[s.cotreat5 <= 1], controls, MODE),
            ("ownership_through5", s[s.cotreat5 <= 1], controls, ownership),
        ]:
            result = discharge_check(data, adjust, mode_terms)
            profit = data[data.for_profit == 1]
            rows.append(dict(setting=setting, variant=variant, for_profit=len(profit),
                             profit_co_above5=(profit.cotreat5 > 1).sum(), **result))
    return pd.DataFrame(rows)


def historical_fit(early, late, controls):
    terms = EXPOSURES + controls
    ids = shared_ids(early, late)
    before, after = early.loc[ids], late.loc[ids]
    delta = differences(before, after, terms)
    varying = [x for x in controls if x != "unit"]
    return pd.concat([
        annual(early).assign(period="2022"),
        compare(before, controls, "matched").assign(period="2022"),
        compare(after, controls, "matched").assign(period="2024"),
        compare(delta, varying, "changes", changes=True).assign(period="2024-2022"),
    ])


def main(history):
    cohort, members, _ = load_inputs()
    controls = ADJUST + imp_terms(cohort)
    sample = shared_model_a(cohort, members, EXPOSURES + controls)
    details = [share_details(sample, "full")]
    for label, subset in settings(sample):
        details.append(share_details(subset, label))
    annual(sample).to_csv(OUTPUT / "therapy_fit.csv", index=False, float_format="%.10g")
    pd.concat(details).to_csv(OUTPUT / "therapy_shares.csv", index=False, float_format="%.10g")
    discharge_by_setting(sample).to_csv(OUTPUT / "therapy_setting.csv", index=False, float_format="%.10g")
    if history:
        early = earlier_sample(earlier_cohort(), EXPOSURES + controls)
        historical_fit(early, sample, controls).to_csv(
            OUTPUT / "therapy_fit_history.csv", index=False, float_format="%.10g"
        )
        discharge_by_setting(early).to_csv(
            OUTPUT / "therapy_setting_history.csv", index=False, float_format="%.10g"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="Include FY 2022 and paired changes")
    main(parser.parse_args().history)
