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
from src.supplementary import cotreatment, linkage_sensitivity, selection_weighted_regression, therapy_fit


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

    def test_measurement_checks_keep_samples_and_separate_test_families(self):
        root = Path("data/processed/mode_mix_post_audit")
        checks = pd.read_csv(root / "measurement_checks.csv")
        periods = pd.read_csv(root / "period_models.csv").query("sample == 'full'")
        keys = ["fy", "outcome", "term"]
        baseline = checks.query("specification == 'model_a'").set_index(keys).sort_index()
        original = periods.set_index(keys).sort_index()
        columns = ["coef", "se", "ci_low", "ci_high", "p"]
        pd.testing.assert_frame_equal(baseline[columns], original[columns])
        np.testing.assert_allclose(baseline.q_bh, original.q_bh_12)
        for year, rows in checks.groupby("fy"):
            self.assertTrue(rows.n.eq({2022: 825, 2024: 938}[year]).all())
            self.assertTrue(rows.clusters.eq(51).all())
        extra = checks.query("family == 'measurement_checks'")
        self.assertEqual(extra.specification.value_counts().to_dict(),
                         {"minutes_per_stay": 24, "observed_rates": 16, "two_year_shares": 8})
        pooled = extra.query("specification == 'two_year_shares'")
        self.assertTrue(pooled.fy.eq(2022).all())
        self.assertEqual(set(pooled.outcome), {"DTC", "RSRR"})
        np.testing.assert_allclose(extra.q_bh, multipletests(extra.p, method="fdr_bh")[1])

    def test_therapy_gains_match_direct_model_comparisons(self):
        cohort, members, primary = load_inputs()
        controls = ADJUST + imp_terms(cohort)
        sample = shared_model_a(cohort, members, EXPOSURES + controls)
        gains = therapy_fit.compare(sample, controls, "full").set_index("outcome")
        shares = therapy_fit.share_details(sample, "full").set_index(["outcome", "term"])
        for outcome, column in OUTCOMES.items():
            def reference_r2(shares):
                terms = " + ".join(controls + shares)
                return smf.ols(f"{column} ~ C(state) + {terms}", sample).fit().rsquared

            full = reference_r2(EXPOSURES)
            row = gains.loc[outcome]
            self.assertAlmostEqual(row.full_r2, full)
            self.assertAlmostEqual(row.joint_gain, full - reference_r2([]))
            self.assertAlmostEqual(row.mode_last, full - reference_r2(["pt5", "slp5"]))
            self.assertAlmostEqual(row.discipline_last, full - reference_r2(["group10", "cotreat5"]))
            for term in EXPOSURES:
                kept = [x for x in EXPOSURES if x != term]
                detail = shares.loc[(outcome, term), :]
                self.assertAlmostEqual(detail.coef, primary.loc[(outcome, term), "coef"])
                self.assertAlmostEqual(detail.unique_gain, full - reference_r2(kept))

    def test_discharge_errors_match_leaving_each_facility_out(self):
        rng = np.random.default_rng(42)
        y = OUTCOMES["DTC"]
        sample = pd.DataFrame(rng.normal(size=(17, 5)), columns=[y, *EXPOSURES])
        sample["state"] = ["A"] * 8 + ["B"] * 8 + ["C"]
        sample["unit"] = 1
        result = therapy_fit.discharge_check(sample, ["unit"], ["group10", "cotreat5"])
        self.assertEqual(result["scored"], 16)  # No second facility in state C.
        formula = f"{y} ~ C(state) + pt5 + slp5"
        for key, extra in [("rmse_base", ""), ("rmse_mode", " + group10 + cotreat5")]:
            errors = []
            for i in range(16):
                model = smf.ols(formula + extra, sample.drop(index=i)).fit()
                prediction = model.predict(sample.loc[[i]]).iloc[0]
                errors.append(sample.loc[i, y] - prediction)
            self.assertAlmostEqual(result[key], np.sqrt(np.mean(np.square(errors))))

    def test_cotreatment_minutes_and_suppression(self):
        raw = pd.read_csv(cotreatment.CURRENT, dtype=str)
        row = raw[raw.SMRY_CTGRY == "PROVIDER"].iloc[[0]].copy()
        row["TOT_EPSD_STAY_CNT"] = "10"
        for discipline, co in [("PT", 25), ("OT", 35), ("SLP", 0)]:
            row[f"TOT_{discipline}_MNTS"] = "400"
            row[f"COTRT_{discipline}_MNTS"] = str(co)
            row[f"INDVDL_{discipline}_MNTS"] = str(400 - co)
            row[f"CNCRNT_GRP_{discipline}_MNTS"] = "0"
        data = cotreatment.per_stay(row).iloc[0]
        self.assertEqual((data.co, data.total, data.share, data.pt_ot_pct), (6, 120, 5, 100))
        row["COTRT_SLP_MNTS"] = "*"
        self.assertTrue(pd.isna(cotreatment.per_stay(row).iloc[0].share))

    def test_stable_controls_require_complete_and_stable_modes(self):
        co = pd.DataFrame([[4, 5, 4], [0, 2, 0], [5.1, 5.1, 5.1], [0, np.nan, 0], [0, 0, 0]])
        group = pd.DataFrame(0.0, index=co.index, columns=co.columns)
        group.loc[4, 1] = 1.1
        self.assertEqual(cotreatment.stable_controls(co, group, 1).tolist(), [0])
        self.assertEqual(cotreatment.stable_controls(co, group, 2).tolist(), [0, 1, 4])

    def test_cotreatment_change_comparisons(self):
        root = Path("data/processed/mode_mix_post_audit")
        table = pd.read_csv(root / "cotreatment_changes.csv").set_index("comparison")
        rising = pd.read_csv(root / "cotreatment_minutes.csv").query("group == 'crossed'")
        self.assertTrue(rising.n.eq(table.loc["stable_1pp", "case_n"]).all())
        for side in ["case", "control"]:
            change = table[side + "_dtc24"] - table[side + "_dtc22"]
            np.testing.assert_allclose(table[side + "_change"], change, atol=1e-7)
        np.testing.assert_allclose(table.gap, table.case_change - table.control_change, atol=1e-7)

    def test_mix_benchmarks_hold_out_the_six_units(self):
        rng = np.random.default_rng(20)
        fields = [cotreatment.DTC, "age", "risk", "log_stays", "dual10", "rural10",
                  "dual_suppressed", "rural_suppressed", "imp10_stroke"]
        a = pd.DataFrame(rng.normal(size=(36, len(fields))), columns=fields)
        b = a + rng.normal(size=a.shape)
        cases, controls = a.index[:6], a.index[6:]
        a.loc[5, "imp10_stroke"] = np.nan
        pred, summary = cotreatment.mix_benchmarks(a, b, cases, controls)
        self.assertTrue(pd.isna(pred.loc[5, "complete_impairments"]))
        self.assertEqual(summary.set_index("model").loc["complete_mean", "cases"], 5)
        b.loc[cases, cotreatment.DTC] += 10
        changed, _ = cotreatment.mix_benchmarks(a, b, cases, controls)
        pd.testing.assert_frame_equal(pred, changed)

    def test_ownership_errors_reproduce_the_setting_comparisons(self):
        root = Path("data/processed/mode_mix_post_audit")
        results = pd.read_csv(root / "cotreatment_errors.csv")
        full = results[results["sample"] == "full"].set_index("year")
        for year, suffix in [(2022, "_history"), (2024, "")]:
            table = pd.read_csv(root / f"therapy_setting{suffix}.csv")
            unit = table[table.setting == "hospital_unit"].set_index("variant")
            row = full.loc[year]
            self.assertEqual(row.high, unit.loc["full", "profit_co_above5"])
            self.assertAlmostEqual(row.rmse_both, unit.loc["ownership_slopes", "rmse_mode"])
            saved = row.scored * (row.rmse_base**2 - row.rmse_both**2)
            self.assertAlmostEqual(saved, row.total_savings, places=4)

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
