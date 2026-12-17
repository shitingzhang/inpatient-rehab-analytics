import unittest
from io import StringIO
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
from src.supplementary.volume_history import analyze, certification, paired_summary, volume_change


class VolumeHistoryTests(unittest.TestCase):
    def test_dates_preserve_provider_keys_and_reject_duplicates(self):
        header = "CMS Certification Number (CCN),Certification Date\n"
        row = "01T123,10/01/2021\n"
        self.assertEqual(certification(StringIO(header + row))["01T123"], pd.Timestamp("2021-10-01"))
        with self.assertRaises(ValueError):
            certification(StringIO(header + row * 2))

    def test_changes_use_paired_observations(self):
        r = paired_summary(pd.Series([1, 5, 6, 9]), pd.Series([2, 3, 20, None]))
        self.assertEqual((r["n"], r["median_change"], r["increased"], r["decreased"]), (3, 1, 2, 1))

    def test_volume_identity_uses_paired_factors(self):
        a = pd.DataFrame({"bene_dstnct_cnt": [20, 30], "tot_epsd_stay_cnt": [20, 60]})
        b = pd.DataFrame({"bene_dstnct_cnt": [40, 15], "tot_epsd_stay_cnt": [80, 45]})
        row = volume_change(a, b)
        self.assertAlmostEqual(row["people_factor"], 1)
        self.assertAlmostEqual(row["frequency_factor"], 3 ** 0.5)
        self.assertAlmostEqual(row["people_factor"] * row["frequency_factor"], row["stay_factor"])
        with self.assertRaises(ValueError):
            volume_change(a, b.assign(bene_dstnct_cnt=0))

    def test_certification_checks_use_all_facilities(self):
        root = ROOT / "data/processed/mode_mix_post_audit"
        history = pd.read_csv(root / "volume_history.csv").set_index("sample")
        timing = pd.read_csv(root / "volume_timing.csv").groupby("dates").sum(numeric_only=True)
        checks = pd.read_csv(root / "volume_baseline.csv").set_index("sample")
        for dates, name, excluded in [("archived", "archive_fy22_large", "exclude_archive_fy22"),
                                      ("consistent", "large_fy22", "exclude_fy22")]:
            self.assertEqual(timing.loc[dates, "n"], checks.loc["all", "n"] - checks.loc[excluded, "n"])
            self.assertEqual(timing.loc[dates, "more_than_double"], history.loc[name, "n"])
        self.assertEqual(history.loc["archive_fy22_large", "n"] + history.loc["large_prior", "n"],
                         history.loc["large", "n"])
        self.assertTrue(history.n.eq(history.linked23).all())
        self.assertTrue((history.people_factor * history.frequency_factor - history.stay_factor).abs().lt(1e-8).all())

    def test_reject_reordered_pairs(self):
        s = pd.DataFrame(index=["a", "b"])
        with self.assertRaisesRegex(ValueError, "aligned"):
            analyze(s, s.iloc[::-1], [])

    def test_snapshot_groups_and_fit(self):
        root = ROOT / "data/processed/mode_mix_post_audit"
        h = pd.read_csv(root / "volume_history.csv").set_index("sample")
        m = pd.read_csv(root / "volume_mix.csv").set_index(["sample", "measure"])
        f = pd.read_csv(root / "volume_baseline.csv").set_index("sample")
        ref = pd.read_csv(root / "period_volume.csv").set_index("sample")
        self.assertEqual(h.loc["large", "n"], ref.loc["outside_twofold", "n"])
        for col in ["n", "units", "both_up", "linked21", "linked23"]:
            self.assertEqual(h.loc["growth", col] + h.loc["decline", col], h.loc["large", col])
        for year in [2022, 2024]:
            key = f"gap_pp_{year}"
            self.assertAlmostEqual(f.loc["all", key], ref.loc["all", key])
        for key in ["risk", "group10"]:
            self.assertLessEqual(h.loc["large", "both_up"], m.loc[("large", key), "increased"])
