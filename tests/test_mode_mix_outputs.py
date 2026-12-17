import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

from sql.export_sql import read_queries
from src.utils import DB, OUTPUT
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms, load_inputs, shared_model_a
from src import model_a_robustness
from src.supplementary import linkage_sensitivity, selection_weighted_regression


class OutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = Path(cls.enterClassContext(TemporaryDirectory()))
        model_a_robustness.build_results(cls.results)
        selection_weighted_regression.build_results(cls.results)

    def test_legacy_quartile_payments_match_reference(self):
        query = dict(read_queries())["query_03.csv"]
        with closing(sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            rows = pd.read_sql_query(query, conn)
        self.assertEqual(rows.avg_pay_per_stay.tolist(), [29442, 26204, 24000, 23029])

    def test_model_a_matches_a_formula_with_state_effects(self):
        cohort, members, primary = load_inputs()
        terms = EXPOSURES + ADJUST + imp_terms(cohort)
        sample = shared_model_a(cohort, members, terms)
        predictors = " + ".join(terms) + " + C(state)"

        for outcome, column in OUTCOMES.items():
            model = smf.ols(f"{column} ~ {predictors}", data=sample)
            result = model.fit(cov_type="cluster", cov_kwds={"groups": sample["state"]}, use_t=True)
            expected = primary.loc[outcome].loc[EXPOSURES]
            np.testing.assert_allclose(result.params[EXPOSURES], expected.coef, atol=1e-8, rtol=0)
            np.testing.assert_allclose(result.bse[EXPOSURES], expected.se, atol=1e-8, rtol=0)

    def test_linkage_refits_match_the_public_table(self):
        with TemporaryDirectory() as folder:
            linkage_sensitivity.build_results(Path(folder))
            actual = pd.read_csv(Path(folder) / "all_36_comparison.csv")
        expected = pd.read_csv("data/processed/linkage_sensitivity/all_36_comparison.csv")
        # The public table omits the identifier of the single excluded facility.
        actual.loc[actual.variant.str.startswith("L2_"), "variant"] = "L2_exclude_single_link"
        pd.testing.assert_frame_equal(actual, expected, atol=1e-8, rtol=0)

    def test_balance_uses_each_outcomes_eligible_population(self):
        table = pd.read_csv(self.results / "selection_balance.csv")
        self.assertEqual(set(table.outcome), set(OUTCOMES))
        members = pd.read_csv(OUTPUT / "model_membership_private.csv", dtype={"ccn": str})
        cohort = pd.read_csv(OUTPUT / "cohort_private.csv", dtype={"ccn": str}).set_index("ccn")
        for outcome, rows in table.groupby("outcome"):
            eligible = members.loc[(members.outcome == outcome) & (members.model == "B_no_composition_all")]
            target = cohort.loc[eligible.ccn]
            expected = {*ADJUST, *EXPOSURES, "tot_epsd_stay_cnt", *("state_" + s for s in target.state)}
            self.assertEqual(set(rows.term), expected)
            self.assertTrue(rows.term.is_unique)
            self.assertTrue(np.isfinite(rows[["smd_before", "smd_after"]]).all(axis=None))
            stats = rows.set_index("term")
            self.assertAlmostEqual(stats.loc["unit", "weighted_mean"], target.unit.mean())
            self.assertAlmostEqual(stats.loc["age", "eligible_mean"], target.age.mean())
            self.assertAlmostEqual(stats.loc["age", "eligible_sd"], target.age.std(ddof=0))
            self.assertAlmostEqual(stats.loc["unit", "smd_after"], 0)

    def test_robustness_tables_cover_every_therapy_comparison(self):
        refits = pd.read_csv(self.results / "linkage_and_volume.csv")
        variants = {"exact_ccn_only", "exclude_zero_overlap_crosswalk", "stay_volume"}
        expected = {
            (outcome, term, variant)
            for outcome in OUTCOMES for term in EXPOSURES
            for variant in variants | ({"quality_measure_volume"} if outcome != "PAY" else set())
        }
        keys = refits.set_index(["outcome", "term", "variant"]).index
        self.assertTrue(keys.is_unique)
        self.assertEqual(set(keys), expected)
        self.assertTrue(np.isfinite(refits[["coef", "se", "ci_low", "ci_high", "p"]]).all(axis=None))
        self.assertTrue(refits.loc[refits.variant.eq("exact_ccn_only"), "hospital_units"].eq(0).all())

    def test_jackknife_retains_primary_estimates_and_adjusts_separately(self):
        keys = ["outcome", "term"]
        primary = pd.read_csv(OUTPUT / "primary_12.csv").set_index(keys).sort_index()
        state = pd.read_csv(self.results / "state_jackknife.csv").set_index(keys).sort_index()
        self.assertTrue(primary.index.equals(state.index))
        np.testing.assert_allclose(state.coef, primary.coef, atol=1e-9, rtol=0)
        np.testing.assert_array_equal(state.clusters, primary.clusters)
        expected = multipletests(state.p, method="fdr_bh")[1]
        np.testing.assert_allclose(state.q_bh_jackknife_12, expected, rtol=1e-8)

    def test_all_estimates_disclosed_once(self):
        t = pd.read_csv(OUTPUT / "all_36_estimates.csv")
        self.assertEqual(len(t), 36)
        self.assertFalse(t.duplicated(["model", "outcome", "term"]).any())
        for _, g in t.groupby(["model", "outcome"]):
            self.assertEqual(set(g.term), set(EXPOSURES))
        self.assertTrue((t.ci_low <= t.coef).all() and (t.coef <= t.ci_high).all())

    def test_bh_family_is_only_primary_twelve(self):
        t = pd.read_csv(OUTPUT / "all_36_estimates.csv")
        mask = t.model.eq("A_complete_composition")
        self.assertEqual(int(mask.sum()), 12)
        self.assertTrue(t.loc[~mask, "q_bh_primary_12"].isna().all())
        expected = multipletests(t.loc[mask, "p"], method="fdr_bh")[1]
        np.testing.assert_allclose(t.loc[mask, "q_bh_primary_12"], expected, rtol=1e-12)
        self.assertTrue((t.loc[mask, "q_bh_primary_12"] > 0).all())

    def test_same_sample_and_subset_rules(self):
        t = pd.read_csv(OUTPUT / "model_membership_private.csv", dtype={"ccn": str})
        for y in OUTCOMES:
            ids = lambda m: set(t.loc[t.outcome.eq(y) & t.model.eq(m), "ccn"])
            self.assertEqual(
                ids("A_complete_composition"), ids("C_no_composition_same_sample")
            )
            self.assertTrue(
                ids("A_complete_composition") <= ids("B_no_composition_all")
            )

    def test_unknown_composition_never_becomes_known(self):
        d = pd.read_csv(OUTPUT / "cohort_private.csv", dtype={"ccn": str})
        terms = [c for c in d if c.startswith("imp10_")]
        self.assertTrue(d.loc[d.composition_unknown, terms].isna().all(axis=None))
        self.assertTrue(d.ccn.is_unique)
        self.assertNotIn("therapy10", d.columns)

    def test_no_legacy_dose_in_new_model(self):
        t = pd.read_csv(OUTPUT / "all_model_terms.csv")
        self.assertNotIn("therapy10", set(t.term))
        self.assertFalse(t.term.str.startswith("legacy_recorded_minutes").any())

    def test_reference_checks_all_nine_models(self):
        t = pd.read_csv(OUTPUT / "statsmodels_checks.csv")
        self.assertEqual(len(t), 9)
        self.assertTrue(t[["coefficient_error", "se_error"]].lt(1e-6).all(axis=None))


if __name__ == "__main__":
    unittest.main()
