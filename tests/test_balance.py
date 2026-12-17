import unittest

import numpy as np
import pandas as pd

from src.cohort import ADJUST, EXPOSURES
from src.supplementary.selection_weighted_regression import balance_table, selection_weights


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
