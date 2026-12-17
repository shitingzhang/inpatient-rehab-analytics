# Earlier analyses and measurement audit

[Current study](../../README.md) · [Study design](../study_design.md) · [Impairment count audit](../../data/processed/mode_mix_post_audit/data_audit.json) · [SQL outputs](historical_sql_outputs.md)

## Why the study changed

After reviewing the first results, I found that the dose measure mixed two recording windows and the impairment counts combined two CMS missing-data categories. Both choices affected what the regression could answer.

| Decision | Historical dose models (v1.2–v1.3) | Current study (Model A) |
|---|---|---|
| Main therapy measure | First-two-week therapy minutes divided by covered days across the full stay. A longer stay could lower the ratio even with the same recorded minutes. | Each therapy share divides category minutes by total therapy minutes from the same recording window. |
| Therapy categories | Group/concurrent therapy and co-treatment entered separately as covariates in the adjusted dose model. | Therapy mode and discipline shares are the main exposures. Co-treatment still has its own share. |
| CMS impairment counts | Both `Less than 11` and `Not Available` were filled with 5. | Use 5 for suppressed counts as a working value and leave unavailable counts missing. Refits with 1 and 10 test the fill assumption. |
| Analytic sample | Eligibility followed the earlier missing-data coding and differed by version and outcome. | Model A uses 938 facilities with calculable impairment profiles. Models B and C separate changes due to sample restriction from those due to case-mix adjustment. |

## Reproducing earlier analyses

Use the [archived source](https://github.com/shitingzhang/rehab-analytics/tree/8dff72e767019461a6069b1d262b9d75f766274e/src) for steps 04, 05, 07–11 and 14, including the historical Power BI exports. To reproduce those analyses, [download that version](https://github.com/shitingzhang/rehab-analytics/archive/8dff72e767019461a6069b1d262b9d75f766274e.zip) into a separate folder. Place the [four CMS files](../study_design.md#source-files) in its `data/raw/` directory and run steps 01 and 02 there. Keep those results separate from the current study.

The [historical output archive](https://github.com/shitingzhang/rehab-analytics/tree/14a4021262c552773a5b2c9315c5bcbbaddac9fd/data/processed) preserves both versions of the screening results, the dose-model diagnostics and all seven descriptive SQL tables.

The [original readmission funnel plot](https://github.com/shitingzhang/rehab-analytics/blob/14a4021262c552773a5b2c9315c5bcbbaddac9fd/reports/figures/funnel_readmission.png) is also archived. The archived step 04 generates the [plot aligned with the saved review flags](../../reports/figures/historical/readmission_rule_alignment.png).

- **Dose and screening (`04` and `05`).** After steps `01` and `02`, run `python src/check_linkage.py` to prepare the linkage audit. Run `04` and `05` with `--as-planned` for the original specification and again without the flag for the revised specification. [Earlier dose results](../../data/processed/historical_dose_v1/analysis/dose_primary_holm.csv) · [Historical v1.3 diagnostics](historical_model_diagnostics.md)
- **Version comparison (step 06).** The [comparison table](../../data/processed/historical_dose_v1/comparison/2_primary_model_all_terms.csv) preserves the historical estimates. The comparison script is unavailable in this repository.
- **Discharge function (`09`, 1,061 facilities per outcome).** This exploratory analysis uses the historical v1.3 model. Run `python src/09_function_outcomes.py` after `02`. [Historical function results and forest plot](historical_function_outcomes.md)
- **Speech-language therapy (`11`, 1,071 facilities).** Facilities with more patients with brain conditions reported a higher speech-language therapy share under the historical impairment coding. [Historical SLP analysis and results](historical_slp_neuro_check.md)
- **Group/concurrent therapy tertiles (`14`).** Keeping equal shares together changed one estimate's sign. All 12 comparisons retained their original 95% interval status relative to zero. [Old and revised estimates](../../data/processed/historical_dose_v1/s9_value_tertiles/s9_12_comparison.csv) · [Reproduction](../../data/processed/README.md#historical-s9-tertile-check)
