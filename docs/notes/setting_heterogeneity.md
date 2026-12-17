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

After [the main analysis](../../README.md#reproduce-the-analysis), run `python -m src.setting_heterogeneity`. It checks certification codes, sample membership, the original group/concurrent coefficients and their clustered standard errors before saving [local results](../../data/processed/README.md#local-runs).

- [Setting distributions](../../data/processed/mode_mix_post_audit/setting_support.csv) include the full and restricted volume samples. The slope weights refer to the linear comparison in each sample. Each positive share band excludes the preceding upper endpoint and includes its own.
- [Slope estimates and contrasts](../../data/processed/mode_mix_post_audit/setting_contrasts.csv) use percentage points for rates and thousands of dollars for payment. The shared-curvature rows compare 0% to 10%. The volume interaction rows use 300 stays as the reference. The two variants beginning with `state_setting` allow a separate intercept for each setting within each state. Only the three whole-sample linear differences have Holm-adjusted p-values.
- [Discharge model fit](../../data/processed/mode_mix_post_audit/setting_fit.csv) reports R² and adjusted R² for all four models, partial R² as fractions, the paired gap change and the change in CI half-width. The deletion columns compare the two single interactions against the same common-slope model after each omission. Positive gains favor volume.
- [Deletion ranges](../../data/processed/mode_mix_post_audit/setting_influence.csv) cover all three linear interactions. No individual facility identifiers are exported.
