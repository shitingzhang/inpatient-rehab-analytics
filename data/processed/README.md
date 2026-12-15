# Processed results

## Current study

| File or directory | Contents |
|---|---|
| [`mode_mix_post_audit/`](mode_mix_post_audit/) | The 938-facility Model A study. Start with [the 12 primary estimates](mode_mix_post_audit/primary_12.csv). |
| [Linkage sensitivity estimates](linkage_sensitivity/all_36_comparison.csv) | Step 13 refits Model A after two separate checks of uncertain facility links. |
| [Covariate balance](mode_mix_post_audit/selection_balance.csv) | Means and standardized differences before and after selection weighting. [Interpretation](../../docs/selection_weighted_regression.md#covariate-balance) |
| [Matching and volume](mode_mix_post_audit/linkage_and_volume.csv) · [State jackknife](mode_mix_post_audit/state_jackknife.csv) | Additional Model A checks across all four therapy shares. [Interpretation and reproduction](../../docs/model_a_robustness.md) |
| [Setting comparisons](mode_mix_post_audit/setting_contrasts.csv) · [Exposure distributions](mode_mix_post_audit/setting_support.csv) · [Influence](mode_mix_post_audit/setting_influence.csv) | [Exploratory setting analysis](../../docs/setting_heterogeneity.md) with separate interaction tests for the three outcomes. |
| [`linkage_audit/`](linkage_audit/) | Facility matching audit used across analyses. |
| [Model A count audit](mode_mix_post_audit/data_audit.json) | Counts suppressed small values separately from unavailable impairment counts. |

## Local runs

The links above point to published snapshots. The [reproduction commands](../../README.md#reproduce-the-analysis) leave those snapshots in place. Step 12 saves all nine files together under `mode_mix_post_audit/runs/<run_id>/`. Run `python src/12_mode_mix_analysis.py --show-current` to find the latest validated directory. Compare its `primary_12.csv` with the [public estimates](mode_mix_post_audit/primary_12.csv) by outcome and term. Small differences in floating-point values can occur across platforms.

Each follow-up below prints its own directory under `mode_mix_post_audit/followups/<script name>/runs/`. The local reports and figures stay together. After a new step 12 run, rerun the follow-ups you need, including the robustness, selection and setting scripts before running the output tests.

| Command after step 12 | Local results |
|---|---|
| `python src/model_a_diagnostics.py` | Diagnostic report, forest plot and residual plots |
| `python src/model_a_robustness.py` | Matching, volume and state jackknife tables |
| `python src/selection_weighted_regression.py` | Weighted regression report and covariate balance table |
| `python src/setting_heterogeneity.py` | Setting distributions, slope contrasts, deletion ranges and a discharge figure |
| `python src/payment_gamma_sensitivity.py` | Payment model comparison |
| `python src/group_share_nonlinearity.py` | Spline report and figure |

`python src/small_count_sensitivity.py` prints the count sensitivity estimates to the console. Step 13 has a [separate results directory](#facility-matching-check).

### Interrupted runs

During a run, `run_status.json` records an incomplete attempt. Only a successful attempt with a complete set of files and matching hashes can supply results to a subsequent analysis. An interrupted run leaves previous batches intact. A follow-up records the hash of the step 12 status file so that a later refit invalidates the earlier comparison.

If a run stops, rerun that step. If the source files or cleaning code changed, restart at step 01, rebuild the database and refit step 12. After a forced shutdown, a `.writer.lock` or `.source-chain.lock` file may remain. Check that the corresponding process has stopped before removing a stale lock. Leave earlier batches and `.staging-*` directories out of the analysis. Keep these directories local because they can contain facility identifiers.

## Shared source records

[CCN crosswalk](ccn_crosswalk.csv) · [Measure periods](irf_measure_periods.csv) · [PAC reference](pac_national_state_reference.csv)

## Historical dose studies

| Directory | Contents |
|---|---|
| [`analysis/`](historical_dose_v1/analysis/) and [`analysis_as_planned/`](historical_dose_v1/analysis_as_planned/) | Revised and as-planned dose results used by the dashboard and the S9 checks. |
| [`comparison/`](historical_dose_v1/comparison/) | Version comparison used by the historical dashboard. |
| [`function_outcomes/`](historical_dose_v1/function_outcomes/) and [`slp_check/`](historical_dose_v1/slp_check/) | Steps 09 and 11, using the earlier coding. |
| [S9 tertile comparisons](historical_dose_v1/s9_value_tertiles/s9_12_comparison.csv) | S9 is the historical sensitivity check that divides facilities into thirds by group/concurrent therapy share. Step 14 repeats it with equal shares kept together. |

In the [Step 01 cleaning audit](audit_log.csv), DQ-21 and DQ-22 record the historical rule that filled unavailable impairment counts with 5.

The historical dose ratio divides first-two-week therapy minutes by covered days across the stay. Model A uses therapy shares from the same window and distinguishes unavailable impairment counts from suppressed small counts. [Measurement audit](../../README.md#methodological-audit--pivot)

[Historical figures](../../reports/figures/historical/) · [Earlier output snapshots](https://github.com/shitingzhang/rehab-analytics/tree/14a4021262c552773a5b2c9315c5bcbbaddac9fd/data/processed) · [SQL output guide](../../docs/historical_sql_outputs.md)

## Reproduce the sensitivity checks

### Facility matching check

After steps 01 and 02, run `python src/check_linkage.py`, `python src/12_mode_mix_analysis.py` and `python src/13_linkage_sensitivity.py` from the repository root. Locate the validated batch under `linkage_sensitivity/runs/` with `python src/13_linkage_sensitivity.py --show-current`. L1 excludes 28 flagged links and L2 excludes a single link. In the public table, `L2_exclude_single_link` labels the single-link check. Adjusted q-values apply to the original Model A estimates. The two refits use unadjusted intervals and p-values.

### Historical S9 tertile check

After steps 01 and 02, run `python src/14_s9_value_tertiles.py` from the repository root. It uses the [as-planned `sensitivity.csv`](historical_dose_v1/analysis_as_planned/sensitivity.csv) and the [revised `sensitivity.csv`](historical_dose_v1/analysis/sensitivity.csv) as benchmarks. The 12 contrasts compare the middle and upper groups with the lowest group in each version. Intervals and p-values are unadjusted.
