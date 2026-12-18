# Does the association with community discharge differ by facility setting?

For a 10-point difference in the share of group or concurrent therapy, the adjusted community discharge rate differed by **+1.21 percentage points in freestanding hospitals** and **+0.14 in hospital units**. The difference between slopes was similar when we allowed each setting to have its own baseline discharge rate in each state. The estimated gap narrowed when we also let the slope vary with Medicare stay volume. The two interactions added little to overall model fit, and their relative contributions differed across periods.

This exploratory analysis followed [Model A](../../README.md#results) and the [facility matching checks](model_a_robustness.md). The original estimates for 938 facilities and their 12-test adjustment remain unchanged.

![Therapy share distributions and differences in community discharge slopes across settings](../../reports/figures/setting_heterogeneity.png)

## What is being compared?

Model A allows the two settings to have different average outcomes but fits one slope for group or concurrent therapy. We added the product of setting and therapy share. The interaction estimates the **hospital unit slope minus the freestanding slope** directly. A negative contrast means a flatter slope in hospital units when both slopes are positive.

A 10-percentage-point higher group or concurrent share corresponds to a 10-point lower individual share at fixed co-treatment and discipline mix. We kept the other Model A covariates, state fixed effects and equal facility weights. Each slope and difference uses the joint coefficient covariance, with CR1 standard errors clustered by state and pointwise 95% intervals based on 50 degrees of freedom in the full sample.

| Outcome per 10-point higher share | Freestanding | Hospital unit | Unit minus freestanding | Raw p | Holm p |
|---|---:|---:|---:|---:|---:|
| Successful community discharge (pp) | +1.21 [0.70, 1.73] | +0.14 [−0.51, 0.78] | −1.07 [−1.80, −0.35] | 0.0043 | 0.0128 |
| Potentially preventable readmission (pp) | +0.191 [0.089, 0.294] | +0.056 [−0.072, 0.184] | −0.135 [−0.316, 0.046] | 0.141 | 0.281 |
| Standardized Medicare payment per stay ($) | 0 [−307, 307] | −82 [−677, 513] | −81 [−622, 459] | 0.763 | 0.763 |

Holm adjustment covers the three linear interaction tests only. The payment estimates are rounded independently. The readmission and payment intervals allow differences in either direction. For discharge, the unit interval also allows a positive association. The exact-match analysis reported elsewhere refits all coefficients within freestanding hospitals. Here, both settings share the other covariate slopes.

## How much do the two settings overlap?

| Facility characteristic | Freestanding | Hospital unit |
|---|---:|---:|
| Facilities | 375 | 563 |
| Therapy share, median [IQR] | 15.80% [5.22, 24.50] | 0.13% [0.00, 2.03] |
| No group or concurrent minutes | 8 | 183 |
| Share above 5% through 10% | 51 | 41 |
| Share above 10% | 233 | 43 |
| Median FY 2024 Medicare stays | 668 | 177 |
| For-profit facilities | 316 | 116 |

The middle halves of the two share distributions do not overlap. Only 43 of 563 units reported a share above 10%. The full-sample linear slope therefore summarizes different parts of the distribution in the two settings.

We checked the original certification numbers against the [CMS provider numbering rules](https://www.cms.gov/files/document/admin-info-24-22-all-revised-2024-08-23.pdf#page=71). The 375 freestanding hospital identifiers ending in 3025–3099 matched directly. The 563 unit identifiers had T (560) or R (3) in position three and all required the crosswalk. Setting and linkage method coincide here. We cannot estimate a separate contribution from linkage error.

### Why does the common slope lie closer to the freestanding estimate?

Freestanding hospitals account for 375 of 938 facilities (40.0%). They have a wider range of therapy shares. With the same adjustment variables in both models, the Model A discharge slope can be written as **0.7145 × 1.211 + 0.2855 × 0.136 ≈ 0.904**. Each facility still has equal weight in the regression.

To obtain 0.2855, we regressed the product of therapy share and the hospital unit indicator on all Model A predictors, including state indicators, and took the coefficient on therapy share. This calculation depends on the predictor values alone. It recovers the common slopes for all three outcomes because the same facilities and predictors enter each model. The proportions describe how two fitted slopes combine in this sample. They have no interpretation as shares of patients or clinical benefit.

## Why did mode add more information in freestanding hospitals?

We refit all coefficients separately by setting, including the state indicators. Each baseline model included discipline shares and the other Model A controls. Adding both mode shares increased the percentage of discharge variance explained by 4.516 points in freestanding hospitals and 0.072 in hospital units. These gains use each setting's own discharge variance. They answer a different question from the interaction test above, which holds the other slopes constant across settings.

### Which share mattered?

In FY 2024 the group or concurrent share varied more in freestanding hospitals, even after adjustment for co-treatment and all other predictors (residual SD 8.02 vs 4.80 percentage points). Its fitted slope per 10 points of share was +0.98 [0.54, 1.41] in freestanding hospitals and +0.16 [−0.44, 0.77] in units. The corresponding discharge differences per residual SD were **+0.78 and +0.08 points**. The unit interval still allows a positive association.

How far does the narrower spread go toward explaining the gap? On the same 4.80-point scale, the two fitted slopes imply discharge differences of +0.47 and +0.08 points. Using the [single-share calculation](model_a_diagnostics.md#why-was-the-discharge-gap-so-large), replacing only the freestanding residual SD with the unit SD reduces the group or concurrent contribution from 2.902 to 1.041 points of R² (2.902 × (4.8045 / 8.0215)²). The observed contribution in units was 0.025. This arithmetic holds the freestanding slope and outcome variance fixed. It describes one share and cannot predict what a change in practice would do.

We also held out each facility in turn. The table shows discharge prediction error in percentage points (RMSE, lower is better). Each column adds the indicated mode variables to the same baseline. The R² gain uses all facilities in the row. Prediction requires another facility of the same type in the same state.

| FY and setting | Scored / total | R² gain, both (pp) | Baseline | Group or concurrent only | Co-treatment only | Both |
|---|---:|---:|---:|---:|---:|---:|
| 2024 freestanding | 365 / 375 | 4.516 | 4.185 | 4.071 | 4.207 | 4.070 |
| 2024 hospital unit | 557 / 563 | 0.072 | 4.668 | 4.678 | 4.680 | 4.691 |
| 2022 freestanding | 306 / 317 | 5.198 | 4.947 | 4.764 | 5.048 | 4.842 |
| 2022 hospital unit | 503 / 508 | 0.268 | 4.637 | 4.642 | 4.643 | 4.649 |

In freestanding hospitals the group or concurrent share alone captured nearly all the improvement in FY 2024 and performed best in FY 2022. Co-treatment helped the in-sample fit in FY 2024 but contributed little to held-out accuracy. Neither variable reduced error in units in either year. The improvements were small. These are internal checks within each period and many facilities appear in both periods.

### Could differences in the sample explain the gap?

| FY 2024 check | Freestanding n | Mode gain (pp) | Unit n | Mode gain (pp) |
|---|---:|---:|---:|---:|
| Omit patient characteristics and impairment shares | 375 | 4.955 | 563 | 0.104 |
| Omit log Medicare stays | 375 | 5.166 | 563 | 0.054 |
| Exclude zero group or concurrent shares | 367 | 4.499 | 380 | 0.112 |
| Limit group or concurrent shares to 0–10% | 142 | 7.000 | 520 | 0.145 |

The gap persisted under these changes in both periods. Applying the same cap still leaves different share distributions and relatively few freestanding hospitals. Within that range, FY 2024 held-out error fell from 5.703 to 5.419 in freestanding hospitals and rose from 4.638 to 4.668 in units. Allowing both mode slopes to vary with log stays in the full samples failed to improve on the simpler two-share model's held-out error in either setting or year.

### Could averaging across owners hide a pattern in units?

In FY 2024, allowing both slopes to differ between for-profit units and all other units increased the gain from 0.072 to 3.474 points. The fitted co-treatment slopes pointed in opposite directions (+0.40 for other units and −3.34 for for-profit units per five points of share). Only 9 of 116 for-profit units exceeded 5% co-treatment. Restricting **all** units to at most 5% left 507 facilities and removed the improvement in held-out error (4.636 baseline vs 4.655 with ownership interactions). In FY 2022 only 2 of 93 for-profit units exceeded 5%, and the interaction model also failed to improve held-out error in the full unit sample.

This exploratory finding depends on sparse observations. We chose 5% to match the five-point contrast in Model A. It has no clinical interpretation as a threshold. Neither ownership nor facility setting identifies the cause of the discharge differences. Referral patterns, baseline function and which patients received each mode remain unobserved.

### What changed at the nine for-profit units?

We traced the nine FY 2024 units above 5% back through the utilization files. Two were already above 5% in FY 2022, six crossed it and one had no FY 2022 utilization row. The last unit reported co-treatment above 5% in FY 2023. Only six of the nine were in both Model A samples. Two had incomplete FY 2022 impairment data, including one of the two already above 5%.

| Same six units that crossed 5% | FY 2022 | FY 2023 | FY 2024 |
|---|---:|---:|---:|
| Units above 5% | 0 | 3 | 6 |
| Median co-treatment share | 3.10% | 4.71% | 7.63% |
| Co-treatment minutes per stay | 40.8 | 53.3 | 108.8 |
| All therapy minutes per stay | 1,349 | 1,378 | 1,412 |
| Mean beneficiary risk score, median across units | 2.50 | 2.45 | 2.20 |

All six shares rose in both annual comparisons. Using each unit's FY 2024 co-treatment minutes per stay with its FY 2022 total put all six above 5%. Changing only the total put one above 5%. The increase came mainly from more recorded co-treatment. We selected these units by their final share, so the trend cannot describe all units.

Across the nine, the median co-treatment share was 7.72% and the median contribution of PT and OT to co-treatment minutes was 99.8%. Among 107 other for-profit units, 63 recorded zero co-treatment. High shares also occurred in 47 units under other ownership (median 8.25%). The files count minutes by discipline during the first two weeks. They cannot identify clinician pairs, elapsed session time, staffing or changes in recording practices.

### Why was the prediction gain smaller in FY 2022?

Eight of the nine FY 2024 units had lower discharge rates than the baseline model predicted when held out. Allowing both mode slopes to vary by ownership reduced error for seven. These nine accounted for **69.6% of the net reduction in summed squared error** across 557 scored units (317.16 of 455.68). Removing just these nine and refitting eliminated the improvement over baseline. The simpler model with only the co-treatment interaction performed about as well as the two-interaction model in the full sample.

| Hospital units | Above 5% / for-profit units | Baseline RMSE | Co-treatment interaction | Both interactions |
|---|---:|---:|---:|---:|
| FY 2024, full | 9 / 116 | 4.668 | 4.579 | 4.579 |
| FY 2024, omit the nine | 0 / 107 | 4.571 | 4.568 | 4.577 |
| FY 2022, full | 2 / 93 | 4.637 | 4.647 | 4.661 |
| FY 2022, broader sample without impairment controls | 7 / 138 | 4.579 | 4.596 | 4.573 |
| FY 2024, broader sample without impairment controls | 11 / 144 | 4.699 | 4.652 | 4.625 |

In FY 2022 the two high-share units in Model A fell on opposite sides of their baseline predictions. Five more high-share units had incomplete impairment data. Including all otherwise eligible units and omitting impairment controls brought back those five. Only three of the seven had smaller errors with both interactions. The annual difference also persisted among the same 437 hospital units. In this matched sample, the two-interaction model raised RMSE by 0.014 points in FY 2022 and reduced it by 0.089 in FY 2024. Sample selection therefore explains part of the count difference but leaves the prediction pattern unresolved. These small groups cannot establish that co-treatment changes a patient's chance of discharge.

### Did discharge rates fall at the six units?

Successful community discharge fell at four of the six units and rose at two. Their mean rate fell by **1.78 percentage points**, while the mean rose by **0.62 points** at 92 units with stable therapy shares. The difference in changes was −2.40 points (approximate 95% Welch interval −6.60 to +1.80). Within the six, larger increases in co-treatment did not consistently accompany larger declines in discharge (Spearman correlation +0.26). The two [CMS discharge windows](longitudinal.md#how-well-did-the-fy-2024-findings-repeat) cover FY 2022–23 and FY 2024–25. They provide one change per unit, so we cannot trace year-by-year discharge trends.

We required for-profit hospital units in both releases, linked identifiers and state, both discharge rates, baseline characteristics and three annual therapy observations. Stable controls stayed at or below 5% co-treatment. From FY 2022 through FY 2024 the maximum minus minimum share had to be at most one percentage point for **each** of co-treatment and group or concurrent therapy.

| Comparison | Rising units | Stable controls | Mean change, rising (pp) | Mean change, stable (pp) | Difference (pp) |
|---|---:|---:|---:|---:|---:|
| One-point range | 6 | 92 | −1.78 | +0.62 | −2.40 |
| Half-point range | 6 | 76 | −1.78 | +0.73 | −2.51 |
| Two-point range | 6 | 102 | −1.78 | +0.63 | −2.41 |
| Positive co-treatment at baseline | 5 | 25 | −0.91 | +1.43 | −2.34 |
| In Model A in both periods | 5 | 61 | −0.91 | +0.81 | −1.72 |
| Three nearest controls per unit | 6 | 17 | −1.78 | +1.23 | −3.00 |

The last three rows use the one-point rule. One of the six lacked FY 2022 impairment data but had a reported discharge rate. Excluding each rising unit in turn left differences from −3.44 to −1.50 points against the same 92 controls.

For each rising unit we also selected the three closest controls by Euclidean distance using baseline discharge rate, log stays, age, risk and both mode shares. We scaled each feature by its SD across eligible units. One control appeared twice among 18 selections. Each rising unit received equal weight. Baseline discharge rates averaged 65.22% versus 65.59% in these comparisons, and stays averaged 159 versus 161. **Baseline co-treatment remained poorly matched.** Five of six units started above the highest share in the entire stable group (2.10%).

The interval treats facility changes as independent and ignores selection of the six by their subsequent therapy patterns. With little overlap, only six units and no earlier discharge trend to check, the comparisons cannot attribute the decline to co-treatment.

[Comparison results](../../data/processed/mode_mix_post_audit/cotreatment_changes.csv) come from the same co-treatment command below. Counts and declines refer to distinct facilities. The nearest-control means count each selection. The six trajectories and control identifiers stay in `outputs/cotreatment_pairs_private.csv`.

### Could patient mix or volume explain the split among the six?

Medicare stays increased at one of the four units where risk-standardized discharge fell, decreased at two and were unchanged at one. Of the two units where discharge rose, one grew and one contracted. Their observed discharge rates changed by −0.04 and +4.43 points, respectively. The first increase (+1.86 points) appeared only on the risk-standardized measure.

We fit linear regressions of the change in risk-standardized discharge using **only the 92 stable controls**. Each unit had equal weight. We then applied those estimates to the six units. We grouped their predictions by the direction of the actual change only after fitting. The groups describe what happened and cannot serve as independent evidence for a treatment effect.

| Predictors | Control leave-one-out RMSE | Predicted change for the four declines | Predicted change for the two increases |
|---|---:|---:|---:|
| Control mean alone | 3.47 | +0.62 | +0.62 |
| Change in log stays | 3.50 | +0.29 | +0.64 |
| Changes in age and risk score | 3.50 | +1.09 | +0.59 |
| All three changes | 3.53 | +0.76 | +0.60 |
| Initial discharge rate alone | 3.30 | +0.91 | +1.59 |
| Initial rate and all three changes | 3.38 | +1.02 | +1.49 |
| **Actual mean change (pp)** | — | **−3.99** | **+2.65** |

All entries are in percentage points. Adding age, risk and volume did little to account for the split and slightly increased prediction error among the controls. In the subset with complete impairment profiles (five units and 61 controls), adding changes in the seven impairment shares increased RMSE from 3.10 to 3.34. The small samples limit precision.

The two largest declines had different histories. At one unit stays fell from 221 to 210 and the stroke share in the Conditions files rose from 21.5% to 33.5%. This increase persisted using one or ten for each suppressed count. At the other, stays rose from 54 to 145 and distinct beneficiaries from 52 to 137. The increase in volume exceeded the range among controls. An unavailable impairment count prevented a comparison of its full profile.

At a smaller unit, eight of nine early impairment counts were suppressed. Changing the common substitution from five to one reversed the estimated direction of the stroke share change. The Conditions files lack row-level dates. Annual utilization, impairment profiles and the two-year discharge measures can cover different patients. These data cannot tell us why individual patients went home.

The same command produces [all ten comparisons](../../data/processed/mode_mix_post_audit/cotreatment_mix.csv). The gap is actual minus predicted change. The social variables are changes in dual eligibility, rural residence and their suppression flags. Annual histories, observed rates, eligible counts and predictions remain local in `outputs/cotreatment_mix_private.csv`.

## Could facility size account for the discharge difference?

Model A already adjusts for log Medicare stays. We asked a different question by letting the **therapy slope** vary with log stay volume as well as setting. At 300 annual Medicare stays, the estimated slopes were +0.87 pp for freestanding hospitals and +0.39 pp for units. Their difference was **−0.48 pp [−1.32, 0.36]**. Each doubling of volume was associated with a +0.28 pp change in slope [−0.09, 0.66]. The model assumes the same volume-related change in both settings. Centering at 300 changes the displayed slopes but leaves their difference unchanged.

We also restricted the analysis to the intersection of the two settings’ 10th–90th percentile ranges for Medicare stays. The resulting 230–443 stay range retained 58 freestanding hospitals and 142 units across 37 state groups. Their median therapy shares still differed (9.53% versus 0.32%). The estimated difference was −1.21 pp [−3.22, 0.80]. This smaller sample gives a less precise comparison. The two checks leave both setting and volume as plausible markers of other differences in care.

## What if the baseline difference between settings varies by state?

The original interaction model assumes the same baseline difference between hospital units and freestanding hospitals in every state. We relaxed that assumption by giving each of the 96 observed state and setting combinations its own intercept. The therapy slopes now use variation among facilities of the same type in the same state. We retained the 938 facilities and clustered standard errors across the original 51 state groups.

| Baseline discharge rate | Slope varies with volume | Freestanding | Hospital unit | Unit minus freestanding (95% CI) |
|---|---|---:|---:|---:|
| Common setting difference across states | No | +1.21 | +0.14 | −1.07 [−1.80, −0.35] |
| Separate intercept for each setting in each state | No | +1.27 | +0.12 | −1.15 [−1.90, −0.41] |
| Common setting difference across states | Yes | +0.87 | +0.39 | −0.48 [−1.32, 0.36] |
| Separate intercept for each setting in each state | Yes | +0.94 | +0.38 | −0.56 [−1.37, 0.24] |

Slopes use percentage points per 10-point higher therapy share. Rows with a volume interaction give slopes at 300 stays. The second and fourth rows are exploratory follow-ups with pointwise intervals. We checked their coefficients independently by subtracting the mean of every variable within each state and setting combination.

Of 47 state groups with freestanding hospitals, 37 had variation in their therapy shares. The corresponding count for hospital units was 42 of 49. The slopes therefore draw on a different set of comparisons in each setting. Both models that allow the slope to vary with volume give intervals spanning zero for the setting difference. Referral patterns and baseline patient function remain possible explanations that these files cannot resolve.

## Which interaction improves fit more?

We compared four models on the same 938 facilities. Every model adjusts for setting and log stays. Only the interaction terms change. The first two columns use the original state fixed effects. The last two allow a different baseline for each setting within each state.

| Therapy slope varies by | R² | Adjusted R² | R², separate baselines | Adjusted R², separate baselines |
|---|---:|---:|---:|---:|
| Neither (common slope) | 0.30915 | 0.25165 | 0.35050 | 0.25873 |
| Setting | 0.31472 | 0.25682 | 0.35617 | 0.26431 |
| Log stays | 0.31648 | 0.25873 | 0.35773 | 0.26609 |
| Both | 0.31713 | 0.25858 | 0.35856 | 0.26614 |

With separate baselines, adding the volume interaction after setting reduced the remaining sum of squared errors by **0.371%**. Adding setting after volume reduced it by **0.129%**. These are partial R² values, each relative to its own reduced model. With the original state effects, the corresponding reductions were 0.353% and 0.096%. For either baseline, adjusted R² differed by less than 0.0002 between the volume-only and joint interaction models.

The interaction terms overlap. After removing the common predictors, their correlation was −0.62 with separate baselines and −0.64 with the original state effects. This makes their individual contributions harder to distinguish. The volume interaction improved in-sample fit slightly more in FY 2024 in all 51 single-state deletions under either baseline. [FY 2022 showed the opposite ordering](period_check.md#which-interaction-improved-fit-in-each-period). These comparisons do not measure performance in new facilities or establish why slopes differ.

## Why did the interval cross zero?

With separate baselines, the gap moved from −1.154 to −0.562 pp. Its state-clustered standard error increased from 0.369 to 0.400 pp (8.4%). The upper endpoint of the 95% interval rose from −0.413 to +0.242 pp. The point estimate moved by **+0.592 pp** and the interval half-width increased by **0.062 pp**. Values are rounded independently. Holding the original half-width fixed would still put the upper endpoint above zero. Widening alone would leave it below zero.

With the original state effects, the gap moved by +0.594 pp and the half-width increased by 0.121 pp. The standard error rose from 0.359 to 0.419 pp. The same pattern holds in both comparisons. Standard errors affect interval width, while the fitted coefficients determine the gap.

The paired change in the gap was **+0.59 pp (95% CI −0.13 to 1.32)** with separate baselines and **+0.59 pp (−0.19 to 1.38)** with the original state effects. Both intervals include zero. The observed attenuation is uncertain.

We computed the change as the joint-model gap minus the setting-only gap. For fixed predictors, regress the volume interaction on all predictors of the setting-only model. If the coefficient on the setting interaction is *a*, the change equals −*a* times the volume interaction coefficient in the joint model. We used this identity to obtain a single state-clustered interval for the change, accounting for the shared observations. This is a pointwise, exploratory comparison.

## Does the choice of therapy range matter?

Using [the existing spline knots](group_share_nonlinearity.md) at 0%, 5%, 15% and 30%, we first allowed common curvature and different linear slopes. The 10-point discharge contrast differed by −1.46 pp [−2.37, −0.55]. We then allowed each setting its own curve and compared the same **five-point** intervals, using all 938 facilities in each fit.

| Therapy share | Freestanding (pp) | Hospital unit (pp) | Unit minus freestanding (pp) |
|---|---:|---:|---:|
| 0% to 5% | +2.51 | −0.42 | −2.93 [−5.27, −0.58] |
| 5% to 10% | +1.38 | −0.17 | −1.55 [−2.59, −0.51] |
| 10% to 15% | +0.54 | +0.14 | −0.40 [−2.17, 1.37] |

The 5% to 10% interval has observations in both settings. The endpoints of the other comparisons deserve caution. Only eight freestanding hospitals had a zero share, and only 17 units fell above 10% through 15%. Each change comes from the full curve fit. The data do not identify a threshold.

Restricting the sample and fitting a straight line asks a different question. With shares up to 20% (781 facilities), the difference per 10 points was −1.88 pp [−3.28, −0.47]. Up to 10% (662 facilities), it was −6.38 pp [−10.18, −2.58]. The latter contrast spans the entire allowed range. Both the fitted slope and the mix of facilities change with the restriction.

## Do a few observations drive the result?

- Excluding the 191 facilities reporting no group or concurrent therapy gave −1.03 pp [−1.83, −0.22].
- Excluding 54 crosswalk links with no shared name tokens gave −0.76 pp [−1.48, −0.03]. Name overlap is an imperfect check of linkage.
- Across 936 estimable single-facility deletions, the discharge slope difference ranged from −1.23 to −0.96 pp. Two facilities had leverage one, so the deletion formula was undefined for them. Rebuilding state fixed effects after each of 51 state-group deletions gave −1.22 to −0.97 pp. These are ranges of point estimates.

The discharge checks followed inspection of the interaction results. Their intervals are pointwise and exploratory. They reuse the same data. Ownership and referral patterns may also differ between settings. For example, 84% of freestanding hospitals and 21% of units were for-profit. The analysis cannot establish that facility setting changes the benefit of therapy for an individual patient.

## Does the pattern recur?

The [earlier period analysis](period_check.md) found a similar linear setting contrast in FY 2022. Unlike the FY 2024 result, its magnitude increased slightly when the slope could vary with stay volume. Both volume-interaction models left considerable uncertainty about the setting contrast.

## Reproduction

For the comparisons above, run `python -m src.supplementary.therapy_fit` after the main analysis. Add `--history` with the [two historical inputs](period_check.md#reproduction) to include FY 2022. The [FY 2024](../../data/processed/mode_mix_post_audit/therapy_setting.csv) and [FY 2022](../../data/processed/mode_mix_post_audit/therapy_setting_history.csv) tables store R² gains as fractions. Each gain includes all mode terms in that row. The baseline omits all of them. Interaction coefficients give the slope change per doubling from 300 stays or the for-profit difference from other owners. Intervals are pointwise and clustered by state. All checks were exploratory.

The [code](../../src/supplementary/therapy_fit.py) computes each leave-one-out error as the ordinary residual divided by one minus leverage. Rows with leverage one in either fit are excluded from both errors. The tests compare this shortcut with explicit refits.

For the nine-unit follow-up, add [FY 2023 utilization](volume_history.md#reproduction) to the FY 2022 and main inputs. Run `python -m src.supplementary.cotreatment`. The [script](../../src/supplementary/cotreatment.py) matches utilization IDs and states and checks original certification numbers across the two endpoint cohorts. It keeps the facility histories in `outputs/cotreatment_private.csv`. Annual [minute summaries](../../data/processed/mode_mix_post_audit/cotreatment_minutes.csv) use medians across facilities with observed minutes. The PT and OT proportion excludes zero co-treatment totals. In the [error comparisons](../../data/processed/mode_mix_post_audit/cotreatment_errors.csv), both interaction models retain both mode shares. Savings equal baseline minus two-interaction squared error, summed within the indicated group. Compare RMSE columns within each row because exclusions change the sample.

After [the main analysis](../../README.md#reproduce-the-analysis), run `python -m src.setting_heterogeneity`. It checks certification codes, sample membership, the original group/concurrent coefficients and their clustered standard errors before saving [local results](../../data/processed/README.md#local-runs).

- [Setting distributions](../../data/processed/mode_mix_post_audit/setting_support.csv) include the full and restricted volume samples. The slope weights refer to the linear comparison in each sample. Each positive share band excludes the preceding upper endpoint and includes its own.
- [Slope estimates and contrasts](../../data/processed/mode_mix_post_audit/setting_contrasts.csv) use percentage points for rates and thousands of dollars for payment. The shared-curvature rows compare 0% to 10%. The volume interaction rows use 300 stays as the reference. The two variants beginning with `state_setting` allow a separate intercept for each setting within each state. Only the three whole-sample linear differences have Holm-adjusted p-values.
- [Discharge model fit](../../data/processed/mode_mix_post_audit/setting_fit.csv) reports R² and adjusted R² for all four models, partial R² as fractions, the paired gap change and the change in CI half-width. The deletion columns compare the two single interactions against the same common-slope model after each omission. Positive gains favor volume.
- [Deletion ranges](../../data/processed/mode_mix_post_audit/setting_influence.csv) cover all three linear interactions. No individual facility identifiers are exported.
