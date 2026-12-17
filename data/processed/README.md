# Processed results

## Current study

| File or directory | Contents |
|---|---|
| [`mode_mix_post_audit/`](mode_mix_post_audit/) | The 938-facility Model A study. Start with [the 12 primary estimates](mode_mix_post_audit/primary_12.csv). |
| [Annual estimates](mode_mix_post_audit/period_models.csv) · [Changes within facilities](mode_mix_post_audit/first_differences.csv) | [Two-period analysis](../../docs/longitudinal.md) of discharge and readmission, including 748 matched facilities. |
| [Linkage sensitivity estimates](linkage_sensitivity/all_36_comparison.csv) | The linkage analysis refits Model A after two separate checks of uncertain facility links. |
| [Covariate balance](mode_mix_post_audit/selection_balance.csv) | Means and standardized differences before and after selection weighting. [Interpretation](../../docs/selection_weighted_regression.md#covariate-balance) |
| [Matching and volume](mode_mix_post_audit/linkage_and_volume.csv) · [State jackknife](mode_mix_post_audit/state_jackknife.csv) | Additional Model A checks across all four therapy shares. [Interpretation and reproduction](../../docs/model_a_robustness.md) |
| [Setting comparisons](mode_mix_post_audit/setting_contrasts.csv) · [Exposure distributions](mode_mix_post_audit/setting_support.csv) · [Influence](mode_mix_post_audit/setting_influence.csv) · [Model fit](mode_mix_post_audit/setting_fit.csv) | [Exploratory setting analysis](../../docs/setting_heterogeneity.md) with separate interaction tests for the three outcomes. |
| [`linkage_audit/`](linkage_audit/) | Facility matching audit used across analyses. |
| [Model A count audit](mode_mix_post_audit/data_audit.json) | Counts suppressed small values separately from unavailable impairment counts. |

## Local runs

The links above point to published snapshots. The [reproduction commands](../../README.md#reproduce-the-analysis) leave those snapshots in place. The main analysis saves all nine files together under `mode_mix_post_audit/runs/<run_id>/`. Run `python -m src.main_analysis --show-current` to find the latest validated directory. Compare its `primary_12.csv` with the [public estimates](mode_mix_post_audit/primary_12.csv) by outcome and term. Small differences in floating-point values can occur across platforms.

Each follow-up below prints its own directory under `mode_mix_post_audit/followups/<script name>/runs/`. The local reports and figures stay together. After a new main fit, rerun the follow-ups you need, including the robustness, selection and setting scripts before running the output tests.

| Command after the main analysis | Local results |
|---|---|
| `python -m src.model_a_diagnostics` | [Diagnostic report](../../docs/model_a_diagnostics.md), forest plot and residual plots |
| `python -m src.model_a_robustness` | Matching, volume and state jackknife tables |
| `python -m src.supplementary.selection_weighted_regression` | Weighted regression report and covariate balance table |
| `python -m src.setting_heterogeneity` | Setting distributions, slope contrasts, model fit, deletion ranges and a discharge figure |
| `python -m src.longitudinal` | [Annual models, first differences and figure](../../docs/longitudinal.md) for the 748 pairs. Requires the [FY 2022 utilization file and September 2024 archive](../../docs/period_check.md#reproduction). The facility-level panel remains in the ignored run directory. |
| `python -m src.supplementary.period_check` | [Discharge estimates](mode_mix_post_audit/period_discharge.csv) and [fit comparisons](mode_mix_post_audit/period_fit.csv) for FY 2022 and FY 2024, including [paired comparisons](../../docs/period_check.md#why-did-the-ranking-reverse) of changes in Medicare volume and therapy shares. Requires [two additional downloads](../../docs/period_check.md#reproduction). |
| `python -m src.supplementary.certification_sensitivity` | [Model A refits by certification date](../../docs/certification_sensitivity.md) with directory counts and paired changes. Requires the [September 2024 archive and FY 2023 utilization file](../../docs/certification_sensitivity.md#reproduction). |
| `python -m src.supplementary.volume_history` | [Four-year volume checks](../../docs/volume_history.md) with certification dates, beneficiary counts and therapy mix. Also requires the [FY 2021 and FY 2023 files](../../docs/volume_history.md#reproduction). |
| `python -m src.supplementary.payment_gamma_sensitivity` | [Payment model comparison](../../docs/payment_gamma_sensitivity.md) |
| `python -m src.supplementary.group_share_nonlinearity` | [Spline report and figure](../../docs/group_share_nonlinearity.md) |

`python -m src.supplementary.small_count_sensitivity` prints the count sensitivity estimates to the console. The linkage analysis has a [separate results directory](#facility-matching-check).

### Interrupted runs

During a run, `run_status.json` records an incomplete attempt. Only a successful attempt with a complete set of files and matching hashes can supply results to a subsequent analysis. An interrupted run leaves previous batches intact. A follow-up records the hash of the main run’s status file so that a later refit invalidates the earlier comparison.

If a run stops, rerun that step. If the source files, cleaning code or [database schema](../../sql/schema.sql) changed, use `python run.py` to rebuild the study. After a forced shutdown, a `.writer.lock` or `.source-chain.lock` file may remain. Check that the corresponding process has stopped before removing a stale lock. Leave earlier batches and `.staging-*` directories out of the analysis. Keep these directories local because they can contain facility identifiers.

## Shared source records

[CCN crosswalk](ccn_crosswalk.csv) · [Measure periods](irf_measure_periods.csv) · [PAC reference](pac_national_state_reference.csv)

## Historical dose studies

[Measurement audit and guide to earlier analyses](../../docs/historical_analyses.md)

| Directory | Contents |
|---|---|
| [`analysis/`](historical_dose_v1/analysis/) and [`analysis_as_planned/`](historical_dose_v1/analysis_as_planned/) | Revised and as-planned dose results used by the dashboard and the S9 checks. |
| [`comparison/`](historical_dose_v1/comparison/) | Version comparison used by the historical dashboard. |
| [`function_outcomes/`](historical_dose_v1/function_outcomes/) and [`slp_check/`](historical_dose_v1/slp_check/) | Steps 09 and 11, using the earlier coding. |
| [S9 tertile comparisons](historical_dose_v1/s9_value_tertiles/s9_12_comparison.csv) | S9 is the historical sensitivity check that divides facilities into thirds by group/concurrent therapy share. Step 14 repeats it with equal shares kept together. |

In the [cleaning audit](audit_log.csv), DQ-21 and DQ-22 record the historical rule that filled unavailable impairment counts with 5.

The historical dose ratio divides first-two-week therapy minutes by covered days across the stay. Model A uses therapy shares from the same window and distinguishes unavailable impairment counts from suppressed small counts. [Measurement audit](../../README.md#methodological-audit--pivot)

[Historical figures](../../reports/figures/historical/) · [Earlier output snapshots](https://github.com/shitingzhang/rehab-analytics/tree/14a4021262c552773a5b2c9315c5bcbbaddac9fd/data/processed) · [SQL output guide](../../docs/historical_sql_outputs.md)

## Reproduce the sensitivity checks

### Facility matching check

After `python run.py`, run these commands from the project root.

```sh
python -m src.supplementary.check_linkage
python -m src.supplementary.linkage_sensitivity
python -m src.supplementary.linkage_sensitivity --show-current
```

Open `comparison.md` in the folder printed by the last command. Each refit starts from Model A. L1 excludes 28 flagged links. L2 excludes one link, labeled `L2_exclude_single_link` in the [public table](linkage_sensitivity/all_36_comparison.csv). Only the original 12 estimates have adjusted q-values. Both refits report unadjusted intervals and p-values.

### Historical S9 tertile check

After steps 01 and 02 in the [archived project](../../docs/historical_analyses.md#reproducing-earlier-analyses), run `python src/14_s9_value_tertiles.py` from that project’s root. It uses the [as-planned `sensitivity.csv`](historical_dose_v1/analysis_as_planned/sensitivity.csv) and the [revised `sensitivity.csv`](historical_dose_v1/analysis/sensitivity.csv) as benchmarks. The 12 contrasts compare the middle and upper groups with the lowest group in each version. Intervals and p-values are unadjusted.
