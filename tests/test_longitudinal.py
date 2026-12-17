import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control

ROOT = Path(__file__).resolve().parents[1]
from src.longitudinal import EXPOSURES, RATES, differences, slopes, support


class PairedTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(724)
        self.terms = EXPOSURES + ["unit", "ownership"]
        columns = EXPOSURES + list(RATES.values())
        self.a, self.b = [
            pd.DataFrame(rng.normal(size=(40, len(columns))), columns=columns)
            for _ in range(2)
        ]
        for s in (self.a, self.b):
            s["unit"] = np.tile([0, 1], 20)
            s["ccn_source"] = s.index.astype(str)
            s["state"] = np.repeat(range(8), 5)
            s["ownership"] = rng.random(40) > 0.4

    def test_pair_integrity(self):
        for bad in [self.b.iloc[::-1], self.b.assign(unit=1), self.b.assign(state="CA"),
                    self.b.assign(ccn_source="x"), self.b.assign(group10=np.nan)]:
            with self.assertRaises(ValueError):
                differences(self.a, bad, self.terms)

    def test_direction_and_constant_effects(self):
        d = differences(self.a, self.b, self.terms)
        self.assertNotIn("unit", d)
        self.assertEqual(set(d.ownership), {-1, 0, 1})
        rev = differences(self.b, self.a, self.terms)
        np.testing.assert_allclose(d.drop(columns="state"), -rev.drop(columns="state"))
        for key in RATES.values():
            np.testing.assert_allclose(d[key], self.b[key] - self.a[key])

    def test_change_slopes_equal_two_way_fixed_effects(self):
        d = differences(self.a, self.b, self.terms)
        x = EXPOSURES + ["ownership"]
        estimates = slopes(d, x, RATES, state_fe=False).set_index(["outcome", "term"])
        # Separate facility intercepts and one common period shift in stacked levels.
        panel = pd.concat([self.a, self.b])
        matrix = np.column_stack([panel[x].astype(float), np.tile(np.eye(40), (2, 1)),
                                  np.repeat([0, 1], 40)])
        for key, y in RATES.items():
            beta = np.linalg.lstsq(matrix, panel[y], rcond=None)[0]
            np.testing.assert_allclose(estimates.loc[key].loc[EXPOSURES, "coef"], beta[:4], atol=1e-9)

    def test_support_includes_both_ten_point_boundaries(self):
        d = differences(self.a, self.b, self.terms)
        d["group10"] = [1, -1, 0.5, 0.1] + [0] * 36
        rows = pd.DataFrame(support(self.a, d, EXPOSURES)).set_index("sample")
        self.assertEqual(rows.loc["at_least_10pp", "n"], 2)
        self.assertEqual(rows.loc["all", "abs_ge1"], 4)
        self.assertEqual(rows.loc["all", "abs_ge5"], 3)
        self.assertAlmostEqual(rows.loc[["freestanding", "hospital_unit"], "variation_fraction"].sum(), 1)

    def test_snapshots_match_previous_analysis_and_adjustments(self):
        root = ROOT / "data/processed/mode_mix_post_audit"
        annual = pd.read_csv(root / "period_models.csv")
        diffs = pd.read_csv(root / "first_differences.csv")
        prior = pd.read_csv(root / "period_discharge.csv").query("variant == 'model_a'")
        for (year, label), rows in annual.groupby(["fy", "sample"]):
            self.assertEqual(len(rows), 12)
            np.testing.assert_allclose(rows.q_bh_12, false_discovery_control(rows.p), atol=1e-8)
            new = rows.query("term == 'group10' and outcome == 'DTC'").iloc[0]
            ref = prior.loc[prior.fy.eq(year) & prior["sample"].eq(label)].iloc[0]
            for k in ["n", "coef", "se", "ci_low", "ci_high"]:
                self.assertAlmostEqual(new[k], ref[k])
        adjusted = diffs.variant.eq("adjusted")
        self.assertEqual(adjusted.sum(), 8)
        self.assertTrue(diffs.loc[~adjusted, "q_bh_8"].isna().all())
        np.testing.assert_allclose(diffs.loc[adjusted, "q_bh_8"],
                                   false_discovery_control(diffs.loc[adjusted, "p"]), atol=1e-8)
        shared = annual.query("sample == 'shared' and term == 'group10'").set_index(["outcome", "fy"])
        for row in pd.read_csv(root / "slope_changes.csv").itertuples():
            gap = shared.loc[(row.outcome, 2024), "coef"] - shared.loc[(row.outcome, 2022), "coef"]
            self.assertAlmostEqual(row.slope_change, gap)
            self.assertAlmostEqual(row.n, 748)
