# Does the discharge association recur in an earlier period?

The positive association recurred. Its magnitude was +1.12 percentage points in FY 2022 and +0.90 in FY 2024 per ten-point higher share of group or concurrent therapy. How the two facility settings differed was harder to explain. In the full samples, allowing the association to vary with Medicare stay volume narrowed the estimated slope difference in FY 2024 only. [Changes in volume within settings](#why-did-the-ranking-reverse) accounted for much of the observed shift in relative fit among matched facilities, with substantial uncertainty.

For the readmission comparison and changes within facilities, see the [paired analysis of both quality rates](longitudinal.md).

## Two non-overlapping reporting periods

We paired each fiscal year of utilization with the two-year quality window starting that October. We used the [Model A](../study_design.md) covariates, definitions of therapy and impairment shares, facility weights, state fixed effects and state-clustered inference in each period. A ten-point rise in group or concurrent share replaces ten points of individual therapy at fixed co-treatment and discipline shares. The outcome is the facility's risk-standardized successful community discharge rate.

| Utilization | Quality window | Eligible / utilization facilities | Common slope (95% CI) | Unit minus freestanding (95% CI) | Same contrast allowing for variation with volume (95% CI) |
|---|---|---:|---:|---:|---:|
| FY 2022 | Oct 2021 – Sep 2023 | 825 / 1,121 | +1.12 [0.73, 1.51] | −0.93 [−1.67, −0.19] | −1.04 [−2.18, 0.10] |
| FY 2024 | Oct 2023 – Sep 2025 | 938 / 1,165 | +0.90 [0.51, 1.30] | −1.07 [−1.80, −0.35] | −0.48 [−1.32, 0.36] |

All estimates are percentage points. The columns correspond to three separate models. All adjust for setting and log Medicare stays. The second adds a share-by-setting interaction. The third also allows the therapy slope to change with log stays. Both intervals in the last column include zero. Comparing individual intervals cannot establish a change over time.

The linear contrast describes different ranges of treatment mix. Freestanding hospitals and hospital units had median group or concurrent shares of 14.76% and 0.08% in the earlier period, and 15.80% and 0.13% in the later period. The limited overlap persists. [Setting-specific checks](setting_heterogeneity.md)

## How much of this comparison involves the same facilities?

We matched 748 facilities on utilization ID, original certification number, state and setting, including 437 hospital units. In this shared subset the common slopes were +1.24 [0.79, 1.69] and +1.02 [0.58, 1.47]. The setting contrasts were −0.87 [−1.60, −0.15] and −0.72 [−1.77, 0.32]. Allowing the slope to vary with volume gave −0.76 [−1.90, 0.38] and −0.12 [−1.27, 1.03].

This retrospective check followed the FY 2024 analysis. The reporting windows are disjoint, but many providers recur and patient overlap cannot be assessed. Each regression compares facilities within one period. Changes in referral, patient mix and coding remain possible. The estimates cannot establish an individual treatment benefit or identify facility size as the explanation. Intervals are pointwise. The original family of 12 tests is unchanged.

## Which interaction improved fit in each period?

We repeated the [four-model comparison](setting_heterogeneity.md#which-interaction-improves-fit-more) with the original state fixed effects. Each entry in the middle columns is the percentage of residual variation in community discharge removed by adding the named interaction last. Both main effects remain in every model. The final column counts how often the volume interaction gave a larger improvement than the setting interaction when each was added separately to the common-slope model.

| Sample | FY | Setting after volume | Volume after setting | Deletions favoring volume |
|---|---:|---:|---:|---:|
| Full (825) | 2022 | 0.457% | 0.012% | 0/51 |
| Full (938) | 2024 | 0.096% | 0.353% | 51/51 |
| Shared (748) | 2022 | 0.247% | 0.013% | 1/51 |
| Shared (748) | 2024 | 0.006% | 0.436% | 51/51 |

Setting contributed more in FY 2022 and volume contributed more in FY 2024. The ordering persisted among the same 748 facilities. Each interaction removed less than half a percent of residual variation when added last. The deletion counts describe sensitivity to individual states. They are correlated refits of each sample.

The two full samples illustrate why an interval can cross zero for different reasons. In FY 2022 the estimated gap became slightly more negative (−0.11 pp change, 95% CI −0.92 to 0.70), while the interval half-width increased by 0.40 pp. In FY 2024 the gap moved toward zero (+0.59 pp change, −0.19 to 1.38) and the half-width increased by 0.12 pp. These paired changes compare models within each year. The next analysis examines the change in relative model fit across years.

## Why did the ranking reverse?

Among the same 748 facilities, the strongest clue was how Medicare stay volume changed **within each setting**. The ranking was sensitive to a small group with large changes in volume. The estimates remain too imprecise to establish a shift in the underlying relationship.

### A common denominator for the two interactions

We added each interaction separately to the same common-slope model. Each gain below is the percentage of that model’s residual sum of squares removed by one interaction. The **gap** is the volume gain minus the setting gain in percentage points (pp). Positive values favor volume. The previous table adds each interaction last, with different denominators. The two approaches rank the models identically because the joint fit is the same in either order.

| Data used for the 748 pairs | Setting gain | Volume gain | Gap (pp) |
|---|---:|---:|---:|
| FY 2022 | 0.553% | 0.320% | −0.234 |
| FY 2022 with FY 2024 stay counts | 0.549% | 0.767% | +0.217 |
| FY 2022 with FY 2024 therapy shares | 0.460% | 0.468% | +0.008 |
| FY 2022 with FY 2024 discharge rates | 0.353% | 0.280% | −0.073 |
| FY 2024 with FY 2022 stay counts | 0.324% | 0.229% | −0.096 |
| FY 2024 | 0.327% | 0.756% | +0.429 |

The gap rose by **0.663 pp**. The gain from volume rose by 0.436 pp and the gain from setting fell by 0.227 pp. Switching only stay counts changed the ranking in either direction. Switching therapy shares alone left the models almost tied. Values are rounded independently.

### Which changes mattered most?

We kept facility, state and setting fixed. For each facility we switched four groups of measurements from FY 2022 to FY 2024, refitting the models at each step. We considered all 16 combinations and averaged the contribution of each group across all 24 orders of replacement (a Shapley decomposition). Every change in log stays or therapy shares also updated the relevant interactions.

| Measurements switched | Mean contribution (pp) | Range over orders (pp) | Approximate 95% interval (pp) |
|---|---:|---:|---:|
| Medicare stay volume | +0.484 | +0.289 to +0.702 | −0.060 to +1.028 |
| Four therapy shares | +0.263 | +0.021 to +0.454 | −0.180 to +0.706 |
| Ownership, patient mix and impairment profile | −0.116 | −0.258 to +0.030 | −0.481 to +0.249 |
| Community discharge rate | +0.032 | −0.134 to +0.167 | −0.597 to +0.661 |
| **Total change** | **+0.663** | | **−0.356 to +1.682** |

The order ranges show how the results depend on which measurements change first. For uncertainty, we omitted the same state group from both years and repeated the decomposition 51 times. We used the delete-one-state jackknife standard error and a t critical value with 50 degrees of freedom. All pointwise intervals include zero. These intervals are approximate for small differences of squared correlations. Hybrid records combine measurements from different periods and serve only to trace how the fitted models respond to the inputs. The decomposition cannot identify causes.

### Was it simply faster growth in one setting?

Starting with FY 2022, we assigned each facility the mean change in log stays for its setting. This left the gap at −0.210 pp. Applying only each facility’s deviation from that mean gave +0.199 pp. Thus the observed ranking was more sensitive to differences in growth among facilities of the same type than to average growth by type.

Stay counts more than doubled at 28 facilities and fell below half their earlier level at two. These 30 facilities included 21 freestanding hospitals and nine hospital units. Their median stay count rose from 127 in FY 2022 to 505 in FY 2024. Their median absolute change in therapy share was 2.25 pp, compared with 0.57 pp in the other 718. A [four-year review of volume and patient mix](volume_history.md) found FY 2022 certification dates in the historical directory for 22 of these 30 facilities. At all 22, both risk scores and group or concurrent therapy shares increased.

Keeping all 748 facilities and other FY 2022 measurements fixed, updating only these 30 stay counts moved the gap from −0.234 to +0.138 pp. Updating only the other 718 counts left it at −0.173 pp. This contrast depends on the starting year. With FY 2024 values for all other measurements, updating the 718 alone also favored volume (+0.184 pp).

| Paired sensitivity analysis | Facilities | FY 2022 gap (pp) | FY 2024 gap (pp) |
|---|---:|---:|---:|
| All matched facilities | 748 | −0.234 | +0.429 |
| Limit FY 2024 stays to 0.5–2 times FY 2022 stays | 748 | −0.234 | +0.369 |
| Exclude pairs outside that range | 718 | +0.154 | +0.364 |
| Exclude largest 1% of absolute log changes | 740 | −0.018 | +0.389 |
| Exclude largest 5% | 710 | +0.052 | +0.062 |
| Exclude largest 10% | 673 | +0.164 | +0.115 |

Capping changed only FY 2024 volume. Exclusion changed the population in both years and chiefly affected the FY 2022 ranking. With 718 pairs the mean contribution from volume fell to +0.195 pp and that from therapy shares was +0.258 pp. The gap favored volume in both years under the tighter 1.5-fold and 1.25-fold restrictions as well. These post hoc checks select facilities using information from both years. We keep all 748 pairs in the main comparison. Large changes alone give no basis for classifying records as errors.

## Reproduction

Run the [main workflow](../../README.md#reproduce-the-analysis) using the original FY 2024 inputs. Save the two additional downloads intact in `data/raw/` under the names below.

| File | CMS source |
|---|---|
| `pac22.csv` | [FY 2022 IRF utilization by provider](https://data.cms.gov/sites/default/files/2025-08/9d5cc2ed-209a-4b91-bf41-cd9e67b54e87/RY_2025_RY_25_PAC_PUF_IRF_2022_main_final_unformatted.csv) |
| `irf24.zip` | [September 25, 2024 IRF archive](https://data.cms.gov/provider-data/sites/default/files/dataset-archives/theme/inpatient-rehabilitation-facilities/inpatient-rehabilitation-facilities_2024-09-25.zip) |

Run `python -m src.supplementary.period_check`. It verifies both file hashes, reads General Information, Conditions and Provider Data from the archive and checks the dates of both quality measures. It rebuilds the earlier crosswalk, cohort and database in a temporary directory. It checks the FY 2024 sample, pooled coefficient and standard error against the main analysis before saving [local results](../../data/processed/README.md#local-runs). The [aggregate estimates](../../data/processed/mode_mix_post_audit/period_discharge.csv) include the setting slopes evaluated at 300 stays for the volume model. The [fit comparisons](../../data/processed/mode_mix_post_audit/period_fit.csv) use the same samples and report partial R² as fractions.

The same run generates three aggregate tables. [Input combinations](../../data/processed/mode_mix_post_audit/period_reversal.csv) give gains in percent and gaps in pp. For the shared and restricted samples, `from_2024` lists the blocks replaced. For the remaining scenarios, the sample label specifies the log-volume change applied to FY 2022 stays and `from_2024` lists the remaining blocks taken from FY 2024. [Average contributions](../../data/processed/mode_mix_post_audit/period_decomposition.csv) include the paired jackknife intervals. [Volume restrictions](../../data/processed/mode_mix_post_audit/period_volume.csv) use inclusive bounds from the reciprocal of each factor to the factor itself. The 30 excluded facilities are summarized descriptively. [Calculation code](../../src/supplementary/period_check.py)
