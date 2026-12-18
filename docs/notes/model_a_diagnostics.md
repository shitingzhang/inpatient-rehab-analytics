# Model A diagnostics

These checks use the 938 facilities in the [main analysis](../../README.md#results) unless otherwise specified.

## Incremental explained variation

How much more can we explain about differences between facilities once we know how they divide therapy time? We fit four models to the same rows. The baseline included all Model A controls and state indicators. We then added mode alone (group or concurrent therapy and co-treatment), discipline alone (PT and SLP), or both. Individual therapy and OT were the reference categories.

| FY 2024 outcome | Baseline R² | Full R² | Both added (pp) | Mode added last (pp) | Discipline added last (pp) |
|---|---:|---:|---:|---:|---:|
| Community discharge | 29.00% | 30.92% | 1.919 | 1.912 | 0.007 |
| Preventable readmission | 34.42% | 36.39% | 1.975 | 1.648 | 0.230 |
| Payment per stay | 24.35% | 24.54% | 0.190 | 0.005 | 0.185 |

Gains are 100 times the change in ordinary R², in percentage points of total outcome variance explained in this sample. The last two columns compare the full model with a model that already includes the other pair. Both pairs describe the same minutes, so their gains need not sum to the joint gain. These descriptive comparisons cannot establish clinical benefit or performance in new facilities.

### Why was the discharge gap so large?

Two things matter for a single share's contribution to R². How much does it still vary after accounting for the other predictors? How steep is its association with discharge? We regressed each share on all other predictors, then multiplied its Model A slope by the residual standard deviation (SD) in the same units.

| Therapy share | Raw SD (pp) | Residual SD (pp) | Discharge difference per residual SD (pp, 95% CI) | R² lost if omitted (pp) |
|---|---:|---:|---:|---:|
| Group or concurrent | 10.35 | 7.05 | +0.637 [0.361, 0.913] | 1.754 |
| Co-treatment | 3.05 | 2.75 | −0.159 [−0.482, 0.164] | 0.109 |
| PT | 3.46 | 2.08 | −0.029 [−0.275, 0.217] | 0.004 |
| SLP | 5.23 | 2.98 | −0.002 [−0.239, 0.235] | <0.001 |

Intervals scale the pointwise state-clustered intervals by the observed residual SD. Squaring each fitted difference and dividing by the discharge variance gives the loss in R². Group or concurrent therapy varied more and had a steeper fitted slope. PT and SLP retained measurable variation, but their fitted slopes were close to zero. Dropping both together also changed the fit very little.

The gap was already present before patient adjustment. With only state, setting, ownership and stay volume as controls, mode added 2.912 points and discipline added 0.193. Adding patient characteristics brought these gains to 2.641 and 0.116. Adding the seven impairment shares reduced them to 1.912 and 0.007. The impairment shares explained just 1.6% of the remaining variation in PT share and 5.0% in SLP share.

The same facilities and therapy shares entered all three outcome models. The ranking changed with the outcome because the slopes changed. For example, omitting group or concurrent share alone cost 1.398 points of R² for readmission and only 0.002 for payment. Omitting SLP alone cost 0.122 points for payment. Its payment interval included zero.

### Where did the gap persist?

With separate regressions for each setting, mode and discipline added **4.516 and 0.112** points for discharge in 375 freestanding hospitals and **0.072 and 0.073** in 563 hospital units. Group or concurrent share had a larger residual SD in freestanding hospitals (8.02 vs 4.80 points) and a steeper discharge slope (+0.98 vs +0.16 points per 10 points of share). Each setting has its own outcome variance and adjustment slopes. The [interaction analysis](setting_heterogeneity.md) tests slope differences under common adjustment slopes.

In FY 2022 (825 facilities), the discharge gap was also larger in freestanding hospitals. In each year's full sample, dropping any one state group preserved the ordering for all three outcomes. Many facilities recur across years. For [changes within 748 facilities](longitudinal.md), mode and discipline added 0.868 and 0.056 points for discharge, but only 0.184 and 0.154 for readmission. No individual change association met the 5% threshold after adjustment for eight tests.

When we [held out each facility in turn](setting_heterogeneity.md#why-did-mode-add-more-information-in-freestanding-hospitals), the group or concurrent share alone slightly reduced discharge prediction error in freestanding hospitals in both years. Neither mode share improved accuracy in hospital units.

[Annual fits](../../data/processed/mode_mix_post_audit/therapy_fit.csv) · [Individual shares](../../data/processed/mode_mix_post_audit/therapy_shares.csv) · [Earlier and matched samples](../../data/processed/mode_mix_post_audit/therapy_fit_history.csv)

## Residuals and influence

RMSE is the root mean squared residual within each quartile of fitted values, expressed in percentage points for DTC and RSRR and in thousands of dollars per stay for PAY. Excess kurtosis is zero for a normal distribution.

| Outcome | Facilities | State groups | Residual skew | Excess kurtosis | RMSE Q1 / Q2 / Q3 / Q4 | Cook’s D > 4/n | Max D | Unit leverage |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| DTC | 938 | 51 | -0.27 | 0.96 | 4.85 / 4.13 / 3.72 / 3.09 | 71 | 0.046 | 2 |
| RSRR | 938 | 51 | 0.17 | 0.03 | 0.67 / 0.70 / 0.76 / 0.77 | 58 | 0.036 | 2 |
| PAY | 938 | 51 | 3.39 | 21.97 | 1.84 / 2.01 / 3.08 / 6.04 | 47 | 0.071 | 2 |

![Residuals, normal Q–Q plots and sorted Cook’s distances by outcome](../../reports/figures/model_a_residual_influence.png)

Cook’s D was computed from the full OLS design matrix and residual mean square, with a dashed line at 4/n in the right-hand panels to flag facilities for closer inspection. Facilities with leverage of one were included in the reported fits. Their classical deletion diagnostics are undefined, so they are omitted from the Cook’s D summaries and leave-one-out ranges.

## Single-facility deletion

For each predictor shown, the range gives the smallest and largest estimates after omitting one facility at a time. These estimates use the exact OLS deletion identity for facilities with leverage below one.

| Outcome | Exposure | Full estimate | Smallest deletion estimate | Largest deletion estimate |
|---|---|---:|---:|---:|
| DTC | group10 | +0.904 | +0.856 | +1.021 |
| DTC | cotreat5 | -0.289 | -0.452 | -0.191 |
| DTC | pt5 | -0.069 | -0.155 | +0.033 |
| DTC | slp5 | -0.004 | -0.054 | +0.036 |
| RSRR | group10 | +0.153 | +0.144 | +0.162 |
| RSRR | cotreat5 | +0.092 | +0.084 | +0.105 |
| RSRR | pt5 | -0.090 | -0.102 | -0.071 |
| RSRR | slp5 | -0.072 | -0.080 | -0.061 |
| PAY | group10 | -0.023 | -0.069 | +0.024 |
| PAY | cotreat5 | +0.041 | -0.050 | +0.178 |
| PAY | pt5 | +0.089 | -0.006 | +0.169 |
| PAY | slp5 | +0.246 | +0.124 | +0.396 |

## Collinearity within states

To assess collinearity after accounting for state fixed effects, each non-state predictor was centered within state and regressed on the remaining centered predictors. The within-state VIF divides the centered predictor’s total sum of squares by the residual sum of squares. The table lists the four therapy terms first, with OT as the reference discipline for PT and SLP.

| Predictor | DTC VIF | RSRR VIF | PAY VIF |
|---|---:|---:|---:|
| group10 | 1.82 | 1.82 | 1.82 |
| cotreat5 | 1.08 | 1.08 | 1.08 |
| pt5 | 2.48 | 2.48 | 2.48 |
| slp5 | 2.64 | 2.64 | 2.64 |
| for_profit | 1.68 | 1.68 | 1.68 |
| government | 1.16 | 1.16 | 1.16 |
| physician | 1.04 | 1.04 | 1.04 |
| unit | 2.88 | 2.88 | 2.88 |
| risk | 1.61 | 1.61 | 1.61 |
| age | 2.01 | 2.01 | 2.01 |
| dual10 | 1.72 | 1.72 | 1.72 |
| rural10 | 1.27 | 1.27 | 1.27 |
| dual_suppressed | 1.50 | 1.50 | 1.50 |
| rural_suppressed | 1.20 | 1.20 | 1.20 |
| log_stays | 2.87 | 2.87 | 2.87 |
| imp10_brain_disease_or_condition_non_traumatic | 1.63 | 1.63 | 1.63 |
| imp10_brain_injury_traumatic | 1.37 | 1.37 | 1.37 |
| imp10_hip_or_femur_fracture | 2.46 | 2.46 | 2.46 |
| imp10_hip_or_knee_replacement_amputation_or_other_bone_or_joint_condition | 1.90 | 1.90 | 1.90 |
| imp10_nervous_system_disorder_excluding_stroke | 2.39 | 2.39 | 2.39 |
| imp10_spinal_cord_any | 1.68 | 1.68 | 1.68 |
| imp10_stroke | 2.62 | 2.62 | 2.62 |

## Reproduction

After `python run.py`, run `python -m src.model_a_diagnostics` for residuals and influence. Run `python -m src.supplementary.therapy_fit` for the FY 2024 comparisons. To include FY 2022 and paired changes, add the [two historical files](period_check.md#reproduction) and run `python -m src.supplementary.therapy_fit --history`.

The [script](../../src/supplementary/therapy_fit.py) saves R² and gains as fractions. The gap is mode minus discipline. State deletion ranges describe sensitivity. In the individual share table, `impairment_partial_r2` is the fraction of remaining **therapy share** variance explained by the impairment variables. Differences use percentage points for rates and thousands of dollars for payment.
