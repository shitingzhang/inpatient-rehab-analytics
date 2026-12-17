# How much do treatment-share estimates move after reweighting the sample?

Facilities with complete impairment data differ in size and setting from the broader eligible population. We refit each Model A regression with weights that match the Model B eligible population on the joint distribution of facility setting and stay-volume quartile.

## Treatment-share estimates

DTC (community discharge) and RSRR (readmission) are reported in percentage points, and standardized Medicare payment (PAY) is reported in dollars per stay. Each change is calculated before rounding. PT and SLP are relative to OT.

| Outcome | Higher share | Original A [95% CI] | Weighted A [95% CI] | Change |
|---|---|---:|---:|---:|
| DTC | Group/concurrent (+10 pp) | +0.904 [+0.513, +1.295] | +0.873 [+0.471, +1.276] | -0.031 |
| DTC | Co-treatment (+5 pp) | -0.289 [-0.877, +0.298] | -0.273 [-0.829, +0.283] | +0.016 |
| DTC | PT share (+5 pp) | -0.069 [-0.662, +0.524] | -0.012 [-0.627, +0.603] | +0.057 |
| DTC | SLP share (+5 pp) | -0.004 [-0.401, +0.394] | +0.003 [-0.407, +0.412] | +0.006 |
| RSRR | Group/concurrent (+10 pp) | +0.153 [+0.087, +0.218] | +0.151 [+0.089, +0.212] | -0.002 |
| RSRR | Co-treatment (+5 pp) | +0.092 [+0.020, +0.165] | +0.082 [+0.014, +0.149] | -0.011 |
| RSRR | PT share (+5 pp) | -0.090 [-0.227, +0.048] | -0.078 [-0.209, +0.052] | +0.011 |
| RSRR | SLP share (+5 pp) | -0.072 [-0.174, +0.030] | -0.070 [-0.167, +0.027] | +0.002 |
| PAY | Group/concurrent (+10 pp) | -23 [-353, +306] | -20 [-362, +322] | +4 |
| PAY | Co-treatment (+5 pp) | +41 [-444, +525] | +65 [-431, +561] | +24 |
| PAY | PT share (+5 pp) | +89 [-459, +637] | +103 [-457, +663] | +14 |
| PAY | SLP share (+5 pp) | +246 [-256, +748] | +278 [-261, +817] | +32 |

Both fits use the same retained facilities, adjustment variables and state fixed effects. Pointwise intervals use state-clustered CR1 standard errors and a t critical value with the number of groups minus one degrees of freedom. For the weighted fit, these intervals condition on the observed weights. The last column shows how the point estimate changes for each comparison. The original BH adjustment applies only to the primary Model A estimates.

## Covariate balance

We compared Model A with all facilities eligible for Model B for each outcome. The standardized mean difference (SMD) is the retained mean minus the eligible mean, divided by the population standard deviation in Model B. We used the same denominator before and after weighting. For binary indicators, the means are proportions.

For the two quality outcomes, the hospital-based share rose from 60.0% to the eligible value of 64.2%. The absolute SMD for log stays fell from 0.122 to 0.020. The age difference widened slightly. Mean age was 77.31 years in the eligible sample, 77.18 in Model A and 77.11 after weighting. The absolute SMD for age rose from 0.057 to 0.090. The payment sample showed a similar pattern.

The table identifies the largest absolute SMD in each set. We assessed the four therapy shares separately to see how the distribution of treatment changed with weighting.

| Variables | Outcome | Largest absolute SMD before | After |
|---|---|---:|---:|
| Adjustment variables | DTC | 0.122 (log_stays) | 0.090 (age) |
| Adjustment variables | RSRR | 0.122 (log_stays) | 0.090 (age) |
| Adjustment variables | PAY | 0.125 (log_stays) | 0.086 (age) |
| State indicators | DTC | 0.042 (state_MS) | 0.045 (state_AR) |
| State indicators | RSRR | 0.042 (state_MS) | 0.045 (state_AR) |
| State indicators | PAY | 0.042 (state_MS) | 0.044 (state_MS) |
| Therapy shares | DTC | 0.040 (cotreat5) | 0.043 (slp5) |
| Therapy shares | RSRR | 0.040 (cotreat5) | 0.043 (slp5) |
| Therapy shares | PAY | 0.040 (group10) | 0.041 (slp5) |

The [full table](../../data/processed/mode_mix_post_audit/selection_balance.csv) gives signed differences and means in model units. It also shows stay counts alongside log stays. Dual eligibility, rural mailing ZIP code and group/concurrent therapy are in units of ten percentage points. The other therapy shares use five points. A blank SMD indicates no variation in the eligible sample.

## Who is represented by the weights?

| Outcome | Retained A | Eligible B | State groups in A | Weight range | Kish effective sample size |
|---|---:|---:|---:|---:|---:|
| DTC | 938 | 1063 | 51 | 1.000–1.387 | 924.1 |
| RSRR | 938 | 1063 | 51 | 1.000–1.387 | 924.1 |
| PAY | 938 | 1065 | 51 | 1.000–1.393 | 923.8 |

For each outcome, stay-volume quartiles within the Model B eligible population were crossed with facility setting (hospital-based unit or freestanding facility) to form eight strata. Each retained facility was weighted by the ratio of eligible to retained facilities in its stratum. The weights sum to the eligible count in each stratum, and Kish’s effective sample size summarizes how much the weights vary.

| Outcome | Setting | Stay quartile | Retained | Eligible | Weight |
|---|---|---|---:|---:|---:|
| DTC | Freestanding | Q1 | 17 | 19 | 1.118 |
| DTC | Freestanding | Q2 | 24 | 26 | 1.083 |
| DTC | Freestanding | Q3 | 101 | 103 | 1.020 |
| DTC | Freestanding | Q4 | 233 | 233 | 1.000 |
| DTC | Hospital unit | Q1 | 181 | 251 | 1.387 |
| DTC | Hospital unit | Q2 | 204 | 238 | 1.167 |
| DTC | Hospital unit | Q3 | 145 | 160 | 1.103 |
| DTC | Hospital unit | Q4 | 33 | 33 | 1.000 |
| RSRR | Freestanding | Q1 | 17 | 19 | 1.118 |
| RSRR | Freestanding | Q2 | 24 | 26 | 1.083 |
| RSRR | Freestanding | Q3 | 101 | 103 | 1.020 |
| RSRR | Freestanding | Q4 | 233 | 233 | 1.000 |
| RSRR | Hospital unit | Q1 | 181 | 251 | 1.387 |
| RSRR | Hospital unit | Q2 | 204 | 238 | 1.167 |
| RSRR | Hospital unit | Q3 | 145 | 160 | 1.103 |
| RSRR | Hospital unit | Q4 | 33 | 33 | 1.000 |
| PAY | Freestanding | Q1 | 16 | 19 | 1.188 |
| PAY | Freestanding | Q2 | 25 | 27 | 1.080 |
| PAY | Freestanding | Q3 | 101 | 103 | 1.020 |
| PAY | Freestanding | Q4 | 233 | 233 | 1.000 |
| PAY | Hospital unit | Q1 | 178 | 248 | 1.393 |
| PAY | Hospital unit | Q2 | 204 | 239 | 1.172 |
| PAY | Hospital unit | Q3 | 148 | 163 | 1.101 |
| PAY | Hospital unit | Q4 | 33 | 33 | 1.000 |

Matching the eight stratum sizes leaves room for differences within each stratum. We cannot assess balance in impairment shares because the excluded facilities lack complete profiles.

## Reproduction

Run `python -m src.supplementary.selection_weighted_regression` from the repository root after the main analysis. [Study design and sample selection](../study_design.md)
