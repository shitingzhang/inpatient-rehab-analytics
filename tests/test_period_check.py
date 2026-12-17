import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.cohort import OUTCOMES
from src.supplementary.period_check import decompose, gains, reversal, shared_ids

from src import clean_data as clean


class PeriodTests(unittest.TestCase):
    def test_period_fit_snapshots_match_contrasts_and_main_sample(self):
        root = Path(__file__).resolve().parents[1] / "data/processed/mode_mix_post_audit"
        keys = ["fy", "sample"]
        comparisons = pd.read_csv(root / "period_fit.csv").set_index(keys)
        gaps = pd.read_csv(root / "period_discharge.csv").query("contrast == 'unit_minus_free'")
        gaps = gaps.set_index(keys + ["variant"])
        self.assertEqual(set(comparisons.index), {(y, s) for y in (2022, 2024) for s in ("full", "shared")})
        for key, r in comparisons.iterrows():
            before, after = gaps.loc[key + ("linear",)], gaps.loc[key + ("volume_interaction",)]
            self.assertEqual(r.n, before.n)
            self.assertEqual(r.clusters, after.states)
            self.assertAlmostEqual(r.gap_shift, after.coef - before.coef)
            self.assertAlmostEqual(r.half_width_change, after.ci_high - before.ci_high - r.gap_shift)
        main = pd.read_csv(root / "setting_fit.csv").set_index("baseline").loc["state"]
        pd.testing.assert_series_equal(comparisons.loc[(2024, "full")], main, check_names=False)

    def test_partial_gains_against_explicit_state_intercepts(self):
        rng = np.random.default_rng(967)
        s = pd.DataFrame({"state": np.repeat(range(6), 20), "unit": [0, 1] * 60,
                          "group10": rng.uniform(0, 3, 120), "log_stays": rng.normal(5, 1, 120),
                          OUTCOMES["DTC"]: rng.normal(size=120)})
        predictors = ["group10", "unit", "log_stays"]
        result = gains(s, predictors, jackknife=True)
        for row, state in zip(result, [None, *s.state.unique()], strict=True):
            d = s if state is None else s.loc[s.state.ne(state)]
            base = np.column_stack([pd.get_dummies(d.state, dtype=float), d[predictors]])
            y = d[OUTCOMES["DTC"]].to_numpy()

            def ssr(x):
                return np.sum((y - x @ np.linalg.lstsq(x, y, rcond=None)[0]) ** 2)

            for col, value in zip(["unit", "log_stays"], row, strict=True):
                extended = np.column_stack([base, d.group10 * d[col]])
                self.assertAlmostEqual(value, 100 * (1 - ssr(extended) / ssr(base)))

    def test_order_average_splits_shared_gain_and_pairs_state_deletions(self):
        a = np.array([1., 2., 3., 4.])
        b = np.array([4., 3., 2., 1.])
        scores = {frozenset(): np.zeros(4), frozenset("a"): a, frozenset("b"): b,
                  frozenset("ab"): a + b + 6}
        rows = pd.DataFrame(decompose(scores, ["a", "b"])).set_index("component")
        self.assertEqual(rows.loc["a", "change_pp"], 4)
        self.assertEqual(rows.loc["b", "change_pp"], 7)
        self.assertEqual(rows.loc["total", "jackknife_se"], 0)
        self.assertAlmostEqual(rows.loc["a", "jackknife_se"], np.sqrt(4 / 3))

    def test_reversal_rejects_misaligned_pairs(self):
        s = pd.DataFrame({"state": ["CA", "CA"], "unit": [0, 1], "ccn_source": ["A", "B"]})
        for late in [s.iloc[::-1], s.assign(unit=0), s.assign(ccn_source=["C", "B"])]:
            with self.assertRaisesRegex(ValueError, "same facilities"):
                reversal(s, late, [])

    def test_paired_snapshots_reproduce_original_ordering_and_sum(self):
        root = Path(__file__).resolve().parents[1] / "data/processed/mode_mix_post_audit"
        fits = pd.read_csv(root / "period_fit.csv").query("sample == 'shared'").set_index("fy")
        swaps = pd.read_csv(root / "period_reversal.csv")
        components = pd.read_csv(root / "period_decomposition.csv")
        checks = pd.read_csv(root / "period_volume.csv").set_index("sample")
        for sample, check in [("shared", "all"), ("within_twofold", "factor_2")]:
            table = swaps.loc[swaps["sample"].eq(sample)].set_index("from_2024")
            self.assertEqual(table.index.nunique(), 16)
            self.assertTrue(table.n.eq(checks.loc[check, "n"]).all())
            for year, key in [(2022, "none"), (2024, "stays+therapy+other+discharge")]:
                gap = table.loc[key, "gap_pp"]
                self.assertAlmostEqual(gap, checks.loc[check, f"gap_pp_{year}"])
                if sample == "shared":
                    r = fits.loc[year]
                    self.assertAlmostEqual(gap, 100 * (r.r2_volume - r.r2_setting) / (1 - r.r2_common))
            values = components.loc[components["sample"].eq(sample)].set_index("component").change_pp
            self.assertAlmostEqual(values.total, values.drop("total").sum())
            self.assertAlmostEqual(values.total, checks.loc[check, "gap_pp_2024"] - checks.loc[check, "gap_pp_2022"])
        self.assertEqual(checks.loc["all", "n"], checks.loc["factor_2", "n"] + checks.loc["outside_twofold", "n"])

    def test_shared_ids_require_consistent_sources_settings_and_states(self):
        early = pd.DataFrame({"ccn_source": list("abcde"), "unit": 1, "state": "CA"}, index=list("ABCDE"))
        later = early.drop("E").copy()
        later.loc["B", "ccn_source"] = "x"
        later.loc["C", "unit"] = 0
        later.loc["D", "state"] = "NY"
        self.assertEqual(list(shared_ids(early, later)), ["A"])

    def test_historical_run_rejects_later_utilization(self):
        pac = pd.DataFrame({"year": ["2024"]})
        with self.assertRaisesRegex(ValueError, "FY 2022"):
            clean.clean_pac(pac, clean.Audit(), year=2022)

    def test_historical_run_rejects_overlapping_window(self):
        qrp = pd.DataFrame({"ccn": ["013025"], "measure_code": ["I_019_02_DTC_RS_RATE"],
                            "score": ["60"], "footnote": ["-"], "start_date": ["10/01/2021"],
                            "end_date": ["09/30/2024"]})
        with self.assertRaisesRegex(ValueError, "September 2023"):
            clean.clean_qrp(qrp, clean.Audit(), {"02T001": "020001"}, year=2022)
