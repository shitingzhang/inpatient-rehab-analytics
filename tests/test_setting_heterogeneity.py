"""Checks for the exploratory setting analysis after the main analysis."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from src.supplementary.group_share_nonlinearity import basis
from src import setting_heterogeneity
from src.cohort import ADJUST, EXPOSURES, MODEL_A, OUTCOMES, imp_terms, load_inputs, load_outcome_sample
from src.regression import clustered_fit, design, fit
from src.setting_heterogeneity import BANDS, check_setting, deletion_gains, influence, linear_design


class SettingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        results = Path(cls.enterClassContext(TemporaryDirectory()))
        setting_heterogeneity.build_results(results)
        cls.rows = pd.read_csv(results / "setting_contrasts.csv")
        cls.comparisons = pd.read_csv(results / "setting_fit.csv").set_index("baseline")
        cls.summary = pd.read_csv(results / "setting_support.csv")
        cohort, members, _ = load_inputs()
        cls.s = load_outcome_sample(cohort, members, MODEL_A, "DTC").copy()

    def test_certification_numbers(self):
        sample = pd.DataFrame(
            {"ccn_source": ["013025", "013099", "01T123", "01R456"], "unit": [0, 0, 1, 1]}
        )
        check_setting(sample)
        for code in ["013024", "013100", "01S123", "01T123", None]:
            sample.loc[0, "ccn_source"] = code
            with self.assertRaises(ValueError):
                check_setting(sample)
        sample.loc[0, ["ccn_source", "unit"]] = ["01S123", 1]
        with self.assertRaises(ValueError):
            check_setting(sample)

    def test_interaction_against_reverse_coding(self):
        # Hospital unit as the reference makes its slope a single coefficient.
        s = self.s.assign(free_interaction=self.s.group10 * (1 - self.s.unit))
        for outcome, y in OUTCOMES.items():
            ref = fit(s, y, EXPOSURES + ADJUST + imp_terms(s) + ["free_interaction"])
            main = self.rows.loc[self.rows.variant.eq("linear") & self.rows.outcome.eq(outcome)]
            main = main.set_index("contrast")
            np.testing.assert_allclose(
                main.loc["hospital_unit", ["coef", "se"]].to_numpy(float),
                ref.loc["group10", ["coef", "se"]],
                atol=1e-8,
            )
            gap = main.loc["unit_minus_free"]
            self.assertAlmostEqual(gap.coef, -ref.loc["free_interaction", "coef"])
            self.assertAlmostEqual(gap.se, ref.loc["free_interaction", "se"])

    def test_setting_weights_recover_pooled_slopes(self):
        _, _, primary = load_inputs()
        full = self.summary.loc[self.summary["sample"].eq("all")].set_index("setting")
        weights = full.slope_weight
        self.assertAlmostEqual(weights.sum(), 1)
        for outcome in OUTCOMES:
            rows = self.rows.loc[self.rows.variant.eq("linear") & self.rows.outcome.eq(outcome)]
            slopes = rows.set_index("contrast").loc[weights.index, "coef"]
            self.assertAlmostEqual(weights @ slopes, primary.loc[(outcome, "group10"), "coef"])

    def test_state_setting_slopes_match_demeaned_fit(self):
        s = self.s
        terms = [t for t in EXPOSURES + ADJUST + imp_terms(s) if t not in ("unit", "group10")]
        x = s[terms].assign(free=s.group10 * (1 - s.unit), hospital=s.group10 * s.unit)
        x["y"] = s[OUTCOMES["DTC"]]
        for variant in ("state_setting", "state_setting_volume"):
            if variant == "state_setting_volume":
                x["volume"] = s.group10 * np.log2(s.tot_epsd_stay_cnt / 300)
            centered = x - x.groupby([s.state, s.unit]).transform("mean")
            predictors = centered.drop(columns="y")
            beta = np.linalg.lstsq(predictors, centered.y, rcond=None)[0]
            slopes = pd.Series(beta, index=predictors.columns)
            rows = self.rows.loc[self.rows.variant.eq(variant)].set_index("contrast")
            np.testing.assert_allclose(rows.loc[["freestanding", "hospital_unit"], "coef"],
                                       slopes[["free", "hospital"]], atol=1e-8)
            self.assertTrue(rows.clusters.eq(s.state.nunique()).all())

    def test_four_fits_from_within_group_residuals(self):
        s = self.s
        x = s[EXPOSURES + ADJUST + imp_terms(s)].copy()
        x["setting"] = s.group10 * s.unit
        x["volume"] = s.group10 * np.log2(s.tot_epsd_stay_cnt / 300)
        y = s[OUTCOMES["DTC"]]
        tss = np.sum((y - y.mean()) ** 2)
        for baseline, row in self.comparisons.iterrows():
            keys = [s.state]
            if baseline == "state_setting":
                keys.append(s.unit)

            within = x - x.groupby(keys).transform("mean")
            if baseline == "state_setting":
                within = within.drop(columns="unit")
            yc = y - y.groupby(keys).transform("mean")
            ssr = {}
            for name, omit in [("common", ["setting", "volume"]), ("setting", ["volume"]),
                               ("volume", ["setting"]), ("both", [])]:
                z = within.drop(columns=omit)
                beta = np.linalg.lstsq(z, yc, rcond=None)[0]
                ssr[name] = np.sum((yc - z @ beta) ** 2)
                df = len(s) - z.shape[1] - y.groupby(keys).ngroups
                self.assertAlmostEqual(row["r2_" + name], 1 - ssr[name] / tss)
                self.assertAlmostEqual(row["adj_r2_" + name], 1 - (ssr[name] / df) / (tss / (len(s) - 1)))
            self.assertAlmostEqual(row.partial_r2_setting_after_volume, 1 - ssr["both"] / ssr["volume"])
            self.assertAlmostEqual(row.partial_r2_volume_after_setting, 1 - ssr["both"] / ssr["setting"])

    def test_paired_shift_and_precision(self):
        rows = self.rows.query("outcome == 'DTC' and contrast == 'unit_minus_free'").set_index("variant")
        for key, first, second in [("state", "linear", "volume_interaction"),
                                   ("state_setting", "state_setting", "state_setting_volume")]:
            a, b = rows.loc[first], rows.loc[second]
            r = self.comparisons.loc[key]
            np.testing.assert_allclose([r.gap_setting, r.gap_both, r.se_setting, r.se_both],
                                       [a.coef, b.coef, a.se, b.se])
            self.assertAlmostEqual(r.gap_shift, b.coef - a.coef)
            self.assertAlmostEqual(b.ci_high - a.ci_high, r.gap_shift + r.half_width_change)
            self.assertAlmostEqual(b.ci_low - a.ci_low, r.gap_shift - r.half_width_change)
            v = self.rows.query("variant == @second and contrast == 'change_per_volume_doubling'").iloc[0]
            # The paired shift is a linear contrast on the joint fit.
            expected = sorted(r.gap_shift * np.array([v.ci_low, v.ci_high]) / v.coef)
            np.testing.assert_allclose([r.shift_low, r.shift_high], expected, atol=1e-8)

    def test_paired_interval_from_cluster_scores(self):
        from scipy.stats import t

        s = self.s
        terms = EXPOSURES[1:] + ADJUST + imp_terms(s)
        a = linear_design(s, terms)
        b = np.column_stack([a, s.group10 * np.log2(s.tot_epsd_stay_cnt / 300)])
        y = s[OUTCOMES["DTC"]].to_numpy()
        # Difference in OLS weights applied to the same joint-model disturbances.
        inv = np.linalg.pinv(b)
        weight = inv[1] - np.linalg.pinv(a)[1]
        residuals = y - b @ (inv @ y)
        scores = pd.Series(weight * residuals, index=s.index).groupby(s.state).sum()
        n, k = b.shape
        g = len(scores)
        se = np.sqrt(scores @ scores * g / (g - 1) * (n - 1) / (n - k))
        limits = weight @ y + t.ppf([0.025, 0.975], g - 1) * se
        r = self.comparisons.loc["state"]
        np.testing.assert_allclose([r.shift_low, r.shift_high], limits, atol=1e-8)

    def test_deletion_gains_match_separate_refits(self):
        rng = np.random.default_rng(84)
        states = np.repeat(np.arange(6), 8)
        x = np.column_stack([np.eye(6)[states], rng.normal(size=len(states))])
        interactions = rng.normal(size=(len(states), 2))
        y = rng.normal(size=len(states))
        for state, gain in enumerate(deletion_gains(x, interactions, y, states)):
            keep = states != state
            base = np.delete(x[keep], state, axis=1)

            def ssr(z):
                return np.sum((y[keep] - z @ np.linalg.lstsq(z, y[keep], rcond=None)[0]) ** 2)

            a, b = [ssr(np.column_stack([base, term])) for term in interactions[keep].T]
            self.assertAlmostEqual(gain, (a - b) / ssr(base))

    def test_spline_changes_from_separate_setting_bases(self):
        s = self.s
        curve = basis(10 * s.group10)
        unit = s.unit.to_numpy()[:, None]
        controls, _ = design(s, EXPOSURES[1:] + ADJUST + imp_terms(s), True)
        matrix = np.column_stack([curve * (1 - unit), curve * unit, controls])
        slopes = np.linalg.lstsq(matrix, s[OUTCOMES["DTC"]], rcond=None)[0][:6].reshape(2, 3)
        pred = basis([0, 5, 10, 15]) @ slopes.T
        rows = self.rows.pivot(index=["outcome", "variant"], columns="contrast", values="coef")
        variants = ["spline_0_5", "spline_5_10", "spline_10_15"]
        estimates = rows.loc["DTC"].loc[variants, ["freestanding", "hospital_unit"]]
        np.testing.assert_allclose(estimates, np.diff(pred, axis=0), atol=1e-8)

    def test_adjustment_and_contrast_units(self):
        r = self.rows
        family = r.variant.eq("linear") & r.contrast.eq("unit_minus_free")
        self.assertEqual(set(r.loc[family, "outcome"]), set(OUTCOMES))
        self.assertEqual(family.sum(), 3)
        self.assertTrue(r.loc[~family, "p_holm_3"].isna().all())
        expected = multipletests(r.loc[family, "p"], method="holm")[1]
        np.testing.assert_allclose(r.loc[family, "p_holm_3"], expected, atol=1e-8)
        np.testing.assert_array_equal(
            r.share_change_pp, np.where(r.variant.str.startswith("spline_"), 5, 10)
        )
        c = r.pivot(index=["outcome", "variant"], columns="contrast", values="coef")
        np.testing.assert_allclose(c.hospital_unit - c.freestanding, c.unit_minus_free, atol=1e-8)

    def test_volume_overlap_and_exposure_bins(self):
        s = self.s
        for _, row in self.summary.iterrows():
            self.assertEqual(row[BANDS].sum(), row.n)
        bounds = s.groupby("unit").tot_epsd_stay_cnt.quantile([0.1, 0.9]).unstack()
        keep = s.tot_epsd_stay_cnt.between(bounds[0.1].max(), bounds[0.9].min())
        rows = self.rows.loc[self.rows.variant.eq("common_volume")]
        self.assertEqual(set(rows.n), {keep.sum()})
        self.assertEqual(set(rows.hospital_units), {s.loc[keep, "unit"].sum()})
        common = self.summary.loc[self.summary["sample"].eq("common_volume")]
        self.assertEqual(common.n.sum(), keep.sum())

    def test_deletion_ranges_match_direct_refits(self):
        rng = np.random.default_rng(713)
        s = pd.DataFrame(
            {
                "unit": [0, 1] * 12,
                "group10": rng.random(24),
                "state": np.repeat(np.arange(6), 4),
                "y": rng.normal(size=24),
            }
        )
        terms = ["unit"]
        model = clustered_fit(s.y.to_numpy(), linear_design(s, terms), s.state.to_numpy())
        ranges = influence(s, terms, model)
        for name, key in [("facility", s.index), ("state", s.state)]:
            estimates = []
            for omitted in key.unique():
                sub = s.loc[key != omitted]
                estimates.append(np.linalg.lstsq(linear_design(sub, terms), sub.y, rcond=None)[0][1])
            self.assertAlmostEqual(ranges[name + "_min"], min(estimates))
            self.assertAlmostEqual(ranges[name + "_max"], max(estimates))
