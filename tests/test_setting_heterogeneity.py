"""Checks for the exploratory setting analysis after step 12."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from group_share_nonlinearity import MODEL, basis, clustered_fit
from irf_common import design, imp_terms
from mode_mix_io import FOLLOWUPS, checked_results, load_inputs, load_outcome_sample
from mode_mix_post_audit import ADJUST, EXPOSURES, OUTCOMES
from setting_heterogeneity import BANDS, check_setting, influence, linear_design
from strict_regression import fit


class SettingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        batch = checked_results(FOLLOWUPS / "setting_heterogeneity")
        cls.rows = pd.read_csv(batch / "setting_contrasts.csv")
        cls.summary = pd.read_csv(batch / "setting_support.csv")
        cohort, members, _ = load_inputs()
        cls.s = load_outcome_sample(cohort, members, MODEL, "DTC").copy()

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
            ref, _, _ = fit(s, y, EXPOSURES + ADJUST + imp_terms(s) + ["free_interaction"])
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
