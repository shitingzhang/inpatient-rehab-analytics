"""Checks for the post hoc certification restrictions on the FY 2024 Model A sample."""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control

ROOT = Path(__file__).resolve().parents[1]
from src.supplementary.certification_sensitivity import OUTCOMES, date_band, deleted_slopes, restrictions
from src.regression import design


class CertificationTests(unittest.TestCase):
    def test_dates_and_revisions(self):
        old = pd.to_datetime(pd.Series(["2023-09-30", None, "2023-10-01", "2024-10-01", "2021-10-01"]))
        new = pd.to_datetime(pd.Series(["2025-05-01", "2021-09-30", "2024-09-30", "2024-10-01", "2021-10-01"]))
        observed = pd.Series([True, False, True, True, True])
        rules = restrictions(old, new, observed)
        self.assertEqual(date_band(old).tolist(), ["fy23", "missing", "fy24", "after_fy24", "fy22"])
        self.assertEqual(rules["before_fy24"].tolist(), [True, True, False, False, True])
        self.assertEqual(rules["exclude_fy24_only"].tolist(), [True, True, False, True, True])
        self.assertEqual(rules["before_fy22"].tolist(), [False, True, False, False, False])
        self.assertFalse(rules["confirmed_before_fy22"].any())
        self.assertFalse(rules["exclude_archive_fy22"].iloc[-1])

    def test_misaligned_records_and_missing_current_dates(self):
        dates = pd.Series(pd.to_datetime(["2020-09-30", "2021-10-01"]))
        observed = pd.Series([True, True])
        with self.assertRaises(ValueError):
            restrictions(dates[::-1], dates, observed)
        with self.assertRaises(ValueError):
            restrictions(dates, dates.mask(observed), observed)

    def test_state_deletions_against_direct_fits(self):
        rng = np.random.default_rng(2204)
        fields = ["group10", "other", OUTCOMES["DTC"], OUTCOMES["RSRR"]]
        s = pd.DataFrame(rng.normal(size=(40, 4)), columns=fields)
        s["state"] = np.repeat(range(5), 8)
        states = [4, 3, 2, 1, 0]
        actual = deleted_slopes(s, fields[:2], states)
        for i, state in enumerate(states):
            sub = s.loc[s.state != state]
            x, names = design(sub, fields[:2], True)
            beta = np.linalg.lstsq(x, sub[fields[2:]], rcond=None)[0]
            np.testing.assert_allclose(actual[i], beta[names.index("group10")], atol=1e-10)

    def test_refits_match_baseline_and_keep_complete_families(self):
        root = ROOT / "data/processed/mode_mix_post_audit"
        refits = pd.read_csv(root / "certification_refits.csv")
        main = pd.read_csv(root / "primary_12.csv")
        keys = ["outcome", "term"]
        for name, group in refits.groupby("sample"):
            self.assertEqual(len(group), 12)
            self.assertEqual(set(group.set_index(keys).index), set(main.set_index(keys).index))
            np.testing.assert_allclose(group.q_within_12, false_discovery_control(group.p), atol=1e-8)
            if name == "full":
                cols = ["n", "clusters", "coef", "se", "ci_low", "ci_high", "p"]
                np.testing.assert_allclose(group.set_index(keys)[cols].sort_index(),
                                           main.set_index(keys)[cols].sort_index(), atol=1e-8)
        changes = pd.read_csv(root / "certification_changes.csv")
        slopes = refits.query("term == 'group10'").set_index(["sample", "outcome"]).coef
        for r in changes.itertuples():
            delta = slopes[r.sample, r.outcome] - slopes["full", r.outcome]
            self.assertAlmostEqual(r.change_pp, delta)
            self.assertAlmostEqual((r.ci_low + r.ci_high) / 2, delta)

    def test_summary_counts_recover_restrictions(self):
        root = ROOT / "data/processed/mode_mix_post_audit"
        d = pd.read_csv(root / "certification_dates.csv")
        n = pd.read_csv(root / "certification_refits.csv").groupby("sample").n.first()
        self.assertEqual(d.n.sum(), n["full"])
        self.assertEqual(d.observed_fy23.sum(), n["observed_fy23"])
        self.assertEqual(d.loc[d.same_date & d.current.eq("before_fy22"), "n"].sum(), n["confirmed_before_fy22"])
        for year, early in [(22, []), (23, ["fy22"]), (24, ["fy22", "fy23"])]:
            levels = ["before_fy22", *early]
            keep = d.archive.isin(levels) | d.current.isin(levels)
            self.assertEqual(d.loc[keep, "n"].sum(), n[f"before_fy{year}"])
