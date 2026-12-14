import json
import sys
import unittest
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from _infra.model_publication import last_successful_result_dir, publish_batch
from mode_mix_io import FOLLOWUPS, RESULTS_DIR, checked_results, followup, load_inputs
from mode_mix_post_audit import ADJUST, EXPOSURES
from selection_weighted_regression import balance_table, selection_weights


class BalanceTests(unittest.TestCase):
    def test_fixed_scale_weights_follow_facility_ids(self):
        target = pd.DataFrame(0.0, index=list("abcd"), columns=ADJUST + EXPOSURES)
        target["state"] = ["A", "A", "B", "B"]
        target["age"] = [60, 65, 70, 85]
        target["tot_epsd_stay_cnt"] = 100
        table = balance_table(target, pd.Series({"d": 1, "a": 3}))
        sd = np.std(target.age)
        age = table.loc["age"]
        self.assertAlmostEqual(age.smd_before, (72.5 - 70) / sd)
        self.assertAlmostEqual(age.smd_after, (66.25 - 70) / sd)
        self.assertAlmostEqual(table.loc["state_A", "weighted_mean"], 0.75)
        self.assertTrue(np.isnan(table.loc["risk", "smd_after"]))

    def test_each_stratum_must_have_support(self):
        target = pd.DataFrame({"unit": [0, 1] * 8, "tot_epsd_stay_cnt": range(1, 17)})
        weights, counts = selection_weights(target, target.iloc[1:])
        self.assertEqual(len(counts), 8)
        self.assertEqual(weights.loc[2], 2)
        self.assertEqual(weights.sum(), len(target))
        with self.assertRaisesRegex(ValueError, "Every target stratum"):
            selection_weights(target, target.drop([0, 2]))


class RunTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(chdir(self.enterContext(TemporaryDirectory())))
        self.enterContext(redirect_stdout(StringIO()))
        self.source = Path("input.csv")
        self.source.write_text("original")
        self.status = RESULTS_DIR / "run_status.json"
        self.publish()

    def publish(self):
        with publish_batch(RESULTS_DIR, ["result.csv"], [self.source]) as dest:
            (dest / "result.csv").write_text("complete")

    def test_interrupt_preserves_previous_run_without_falling_back(self):
        first = checked_results()
        with self.assertRaises(KeyboardInterrupt):
            with publish_batch(RESULTS_DIR, ["result.csv"], [self.source]) as dest:
                (dest / "result.csv").write_text("partial")
                with self.assertRaises(RuntimeError):
                    load_inputs()
                raise KeyboardInterrupt
        self.assertEqual(json.loads(self.status.read_text())["status"], "failed")
        self.assertEqual(last_successful_result_dir(RESULTS_DIR), first)
        self.assertEqual((first / "result.csv").read_text(), "complete")
        with self.assertRaises(RuntimeError):
            load_inputs()
        self.publish()
        self.assertNotEqual(checked_results(), first)

    def test_incomplete_set_and_changed_inputs_block_publication(self):
        with self.assertRaisesRegex(ValueError, "output set"):
            with publish_batch(RESULTS_DIR, ["a.csv", "b.csv"], []) as dest:
                (dest / "a.csv").touch()
        with self.assertRaisesRegex(RuntimeError, "inputs changed"):
            with publish_batch(RESULTS_DIR, ["a.csv"], [self.source]) as dest:
                (dest / "a.csv").touch()
                self.source.write_text("changed")
        with self.assertRaises(RuntimeError):
            checked_results()

    def test_stale_source_and_altered_result_are_rejected(self):
        batch = checked_results()
        self.source.write_text("replacement")
        with self.assertRaisesRegex(RuntimeError, "Input changed"):
            checked_results()
        self.source.write_text("original")
        (batch / "result.csv").write_text("replacement")
        with self.assertRaisesRegex(ValueError, "checksum"):
            checked_results()

    def test_new_primary_invalidates_prior_and_in_progress_followups(self):
        Path("src").mkdir()
        Path("src/check.py").touch()
        root = FOLLOWUPS / "check"
        with followup("check.py", ["check.csv"]) as (dest, primary):
            self.assertEqual(primary, checked_results())
            (dest / "check.csv").touch()
        checked_results(root)
        self.publish()
        with self.assertRaisesRegex(RuntimeError, "Input changed"):
            checked_results(root)
        with self.assertRaisesRegex(RuntimeError, "Step 12 changed"):
            with followup("check.py", ["check.csv"]) as (dest, _):
                (dest / "check.csv").touch()
                self.publish()
        with self.assertRaises(RuntimeError):
            checked_results(root)

    def test_snapshot_alone_is_never_a_local_run(self):
        self.status.unlink()
        (RESULTS_DIR / "primary_12.csv").write_text("snapshot")
        with self.assertRaisesRegex(RuntimeError, "No local run"):
            load_inputs()
