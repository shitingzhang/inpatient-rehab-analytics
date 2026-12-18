# Do changes in therapy mix track changes in outcomes?

Facilities with a higher share of group or concurrent therapy had higher community discharge rates in both periods. The readmission association was weaker in FY 2022. When we compared **changes at the same facilities**, the discharge estimate remained positive but was sensitive to adjustment and sample restrictions. The readmission interval included changes in either direction.

![Adjusted slopes for both outcomes in the two periods and in first differences](../../reports/figures/longitudinal.png)

## How well did the FY 2024 findings repeat?

The two [CMS quality measures](../study_design.md#how-the-two-quality-measures-differ) use the same codes in both releases. We verified their dates in the provider files. The earlier rates cover October 2021 through September 2023 and the later rates October 2023 through September 2025. Model A uses the first fiscal year of therapy data in each period. A [separate check](../manuscript_supplement.md#therapy-minutes-observed-rates-and-timing) pooled both years of therapy minutes for the earlier period.

We repeated [Model A](../../README.md#results) using equal facility weights, the same four therapy shares and adjustment variables, and state fixed effects. Each estimate below is a difference in rate **percentage points (pp)** per 10 pp higher group or concurrent share, offset by a lower individual share. Intervals are pointwise 95% intervals using state-clustered CR1 standard errors and 50 degrees of freedom.

| Sample | FY | Community discharge (pp) | Potentially preventable readmission (pp) | Readmission q |
|---|---|---:|---:|---:|
| Full, 825 facilities | 2022 | +1.121 [0.732, 1.509] | +0.084 [0.002, 0.167] | 0.274 |
| Full, 938 facilities | 2024 | +0.904 [0.513, 1.295] | +0.153 [0.087, 0.218] | <0.001 |
| Same 748 facilities | 2022 | +1.241 [0.794, 1.687] | +0.076 [−0.012, 0.164] | 0.530 |
| Same 748 facilities | 2024 | +1.025 [0.581, 1.468] | +0.158 [0.066, 0.249] | 0.007 |

We applied Benjamini–Hochberg separately to the 12 comparisons in each row, including payment to preserve the Model A family. All four discharge q values were below 0.001. For readmission in the full FY 2022 sample, the unadjusted p value was 0.046. The direction recurred, but evidence after adjustment was weak. The full FY 2024 results reproduce the original 12 tests. The earlier analysis is retrospective and shares facilities with the later one.

**Did the slopes themselves change?** Among the same 748 facilities, the FY 2024 slope minus the FY 2022 slope was −0.216 pp for discharge (approximate 95% interval −0.695 to +0.263) and +0.082 pp for readmission (−0.011 to +0.174). We omitted the same state group from both years in each of 51 jackknife refits. Neither interval establishes a change in the cross-sectional association.

## What changed within facilities?

We matched the utilization ID, original certification number, state and setting. This yielded 311 freestanding hospitals and 437 hospital units. We calculated FY 2024 minus FY 2022 for each measure, then regressed each rate change on the four therapy share changes and changes in the other Model A covariates. A common intercept captures the average time shift at zero predictor change. Stable facility characteristics, including state and setting, cancel. This estimates the same slopes as a two-period model with facility and year fixed effects.

| Outcome | Per 1 pp greater increase in therapy share | Per 10 pp | Raw p | Adjusted q |
|---|---:|---:|---:|---:|
| Community discharge | +0.072 [0.009, 0.135] | +0.721 [0.088, 1.353] | 0.026 | 0.210 |
| Potentially preventable readmission | +0.007 [−0.011, 0.024] | +0.065 [−0.111, 0.242] | 0.460 | 0.736 |

For example, a facility whose group or concurrent share rose by 1 pp more than another facility’s had an estimated 0.072 pp greater change in discharge rate at the same changes in the other predictors. The two columns rescale the same linear coefficient. We adjusted the eight longitudinal comparisons (four shares and two rates) together. None met the 5% threshold. The positive discharge estimate is suggestive. The readmission estimate is too imprecise to rule out a decrease or an increase.

## How much change was observed?

The median absolute change in group or concurrent share was **0.64 pp**, with medians of 2.05 pp in freestanding hospitals and 0.10 pp in units. Of 748 facilities, 325 changed by at least 1 pp, 80 by at least 5 pp and 21 by at least 10 pp (19 increases and two decreases). This makes a 1 pp comparison easier to relate to the observed changes.

The 21 facilities accounted for 43.9% of the adjusted variation in share changes. We regressed the share change on the other change predictors and divided the sum of squared residuals in those facilities by the total. This measures how much exposure variation they contribute, irrespective of either outcome.

## How sensitive are the change estimates?

Each check changes one aspect of the adjusted analysis. These pointwise intervals are exploratory. All slopes below use the 10 pp scale for comparison with Model A.

| First-difference model | Facilities | Discharge (pp) | Readmission (pp) |
|---|---:|---:|---:|
| All changes in Model A predictors | 748 | +0.721 [0.088, 1.353] | +0.065 [−0.111, 0.242] |
| Four therapy shares alone | 748 | +0.592 [−0.080, 1.263] | +0.019 [−0.163, 0.200] |
| Separate time shift for each state | 748 | +0.680 [0.036, 1.325] | +0.110 [−0.089, 0.309] |
| Consistent certification before FY 2022 | 686 | +0.572 [−0.076, 1.219] | +0.071 [−0.122, 0.263] |
| Stay ratio from 0.5 to 2 | 718 | +0.601 [−0.030, 1.232] | +0.065 [−0.125, 0.254] |
| Unchanged ownership category | 737 | +0.650 [−0.015, 1.316] | +0.065 [−0.112, 0.242] |
| Absolute share change below 10 pp | 727 | +0.837 [0.110, 1.564] | +0.015 [−0.270, 0.300] |

The estimated discharge association persisted in direction without the 21 largest changes, although the 10 pp scale then exceeds any single observed absolute change. The intervals included zero under several other restrictions. Readmission intervals included zero throughout. The state-specific model adds state indicators to the changes. The ownership check addresses sparse transitions, including just one change in the physician-ownership indicator. The certification and stay-volume checks use the [previous definitions](volume_history.md). None of these checks changes the original cohort.

Differencing removes additive facility characteristics that stay fixed. Patient selection, referral patterns and recording practices can change over time. Measurement error can be especially important when changes are small. The two-year rate windows extend beyond the therapy years, and the two outcomes have different eligible stays. We cannot infer a patient-level treatment effect or a discharge–readmission trade-off.

## Reproduction

Run [the main analysis](../../README.md#reproduce-the-analysis) and save [the two historical downloads](period_check.md#reproduction) under their specified names. Run `python -m src.longitudinal`. The [script](../../src/longitudinal.py) reconstructs the earlier cohort and verifies the FY 2024 sample and Model A results. It uses the same historical files as the discharge check. No extra utilization years are needed.

The [local output folder](../../data/processed/README.md#local-runs) includes `paired_cohort_private.csv` with 1,496 rows keyed by year and facility. This file contains provider identifiers and stays in `outputs/`. The summaries below contain no facility identifiers.

[Annual models](../../data/processed/mode_mix_post_audit/period_models.csv) · [First differences](../../data/processed/mode_mix_post_audit/first_differences.csv) · [Observed changes](../../data/processed/mode_mix_post_audit/change_support.csv) · [Paired slope differences](../../data/processed/mode_mix_post_audit/slope_changes.csv)

Annual payment coefficients use thousands of dollars per stay. Therapy contrasts use 10 pp for group or concurrent therapy and 5 pp for the other shares. Only the adjusted first-difference model has q values in the change table. The six sensitivity checks are reported without additional multiplicity adjustments.
