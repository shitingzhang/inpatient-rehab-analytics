# Supplementary methods and results

[Paper](manuscript.md) · [Selection](#sample-selection-and-measurement) · [Sensitivity](#sensitivity-analyses) · [Measurement](#therapy-minutes-observed-rates-and-timing) · [Model fit](#how-much-did-therapy-mix-explain) · [Setting](#setting-and-period-comparisons) · [Changes](#changes-within-facilities) · [Reproduction](#reproduction-and-evidence-sources)

## Sample selection and measurement

We read identifiers as text. For a hospital unit, we replaced the third character of its certification number with each possible digit and retained eligible utilization identifiers. We excluded identifiers already used by another source facility. When multiple candidates remained, we required at least 95% agreement on the replacement digit among unique matches for that letter. Of 563 linked units in Model A, 558 had unique matches and five required this rule. One refit in Table S2 excludes 54 inferred matches without shared name tokens.

We combined the two spinal cord categories among nine impairment groups and omitted the residual category from the model. Where CMS indicated a small count below 11, we used five. This affected 647 facilities. An unavailable count or missing category left the whole profile unknown. For percentages marked with an asterisk in the utilization file, we divided five by the reported beneficiary count and retained suppression indicators. The plus sign for unavailable dual eligibility remained missing. Table S5 varies these substitutions.

**Table S1. Separating sample restriction from impairment adjustment**

| Model | Rate sample | Payment sample | Discharge | Readmission | Payment |
|---|---:|---:|---:|---:|---:|
| B | 1,063 | 1,065 | 0.960 | 0.180 | −127 |
| C | 938 | 938 | 1.028 | 0.193 | −112 |
| A | 938 | 938 | 0.904 | 0.153 | −23 |

*Estimates compare facilities differing by 10 points in group or concurrent share. Rates are in percentage points and payments in dollars per stay. Each quality outcome had the sample size shown.*

Models B and C omit impairment shares. Model B includes all otherwise eligible facilities. Model C uses the Model A sample. Restricting the sample raised both rate estimates slightly. Adding impairment shares on the same sample reduced both. These changes cannot quantify residual bias.

### Reweighting and balance

Within each setting and quartile of Medicare stays, we weighted each retained facility by the eligible count divided by the retained count. We defined quartiles in the eligible sample for each outcome. We divided differences in means by the eligible sample standard deviation. For both rate models the absolute standardized difference for log stays fell from 0.122 to 0.020, while that for age rose from 0.057 to 0.090. Missing impairment profiles precluded assessing balance in those shares.

## Sensitivity analyses

**Table S2. Adjusted associations per 10 points of group or concurrent therapy**

| Specification | Facilities | Discharge | Readmission | Payment |
|---|---:|---:|---:|---:|
| Model A | 938 | 0.904 | 0.153 | −23 |
| Certified before FY 2024 | 912 | 0.949 | 0.161 | −82 |
| Same pre-FY 2022 date in both directories | 807 | 1.003 | 0.159 | 31 |
| Weight by setting and volume | 938 | 0.873 | 0.151 | −20 |
| Weight by Medicare stays | 938 | 1.070 | 0.172 | −100 |
| Exclude links without name overlap | 884 | 1.021 | 0.153 | −9 |
| Direct identifiers only | 375 | 0.975 | 0.122 | 72 |
| Small counts set to 1 | 938 | 0.910 | 0.156 | −28 |
| Small counts set to 10 | 938 | 0.897 | 0.149 | −24 |

*Units match Table S1. Direct identifier matches were all freestanding hospitals. This restriction changes the population and removes the constant setting indicator.*

We took the earliest certification date recorded in the September 2024 and September 2026 CMS directories. We excluded 25 facilities with dates in FY 2024 and one with a later date only. Relative to Model A, the changes were +0.045 points for discharge (paired state jackknife 95% interval −0.024 to 0.115) and +0.008 for readmission (−0.003 to 0.019). The [certification analysis](notes/certification_sensitivity.md) also examines the earlier FY 2022 certification cohort and prior-year utilization.

In direct matches the readmission interval included zero (−0.003 to 0.246). Across 51 refits omitting one state group at a time, discharge estimates ranged from 0.826 to 0.983 and readmission estimates from 0.142 to 0.173. We also omitted one facility at a time. Two facilities had leverage one, leaving 936 estimable deletions. Discharge estimates ranged from 0.86 to 1.02.

Changing the small count from one to five to ten gave co-treatment estimates for readmission of 0.094, 0.092 and 0.092 points per five points of therapy share. Their adjusted p values were 0.046, 0.053 and 0.060. The estimated magnitude varied little even though the values crossed the conventional threshold.

### Therapy minutes, observed rates and timing

**Table S2a. Adjusted differences in percentage points per 10 percentage points more group or concurrent therapy**

| First FY | Specification | Community discharge (95% CI) | Readmission (95% CI) |
|---|---|---:|---:|
| 2024 | Model A | 0.904 (0.513 to 1.295) | 0.153 (0.087 to 0.218) |
| 2024 | Adjust for minutes per stay | 0.911 (0.526 to 1.295) | 0.154 (0.088 to 0.221) |
| 2024 | Observed rates | 0.989 (0.480 to 1.498) | 0.203 (0.064 to 0.342) |
| 2022 | Model A | 1.121 (0.732 to 1.509) | 0.084 (0.002 to 0.167) |
| 2022 | Adjust for minutes per stay | 1.137 (0.753 to 1.521) | 0.079 (−0.005 to 0.163) |
| 2022 | Observed rates | 1.267 (0.817 to 1.716) | 0.061 (−0.115 to 0.237) |
| 2022 | FY 2022–2023 therapy shares | 1.114 (0.691 to 1.537) | 0.088 (0.005 to 0.172) |

We changed one measure at a time in the same 938 or 825 facilities. For the first check, we added reported PT, OT and SLP minutes in the first two weeks divided by Medicare stays as a linear covariate. These totals count minutes by discipline and can include overlapping treatment time. For the second check, we replaced the CMS risk-standardized rates with observed rates for the same dates and retained all regression covariates.

For all 825 earlier facilities, we matched utilization identifiers and states, summed minutes by mode and discipline across FY 2022 and 2023, then recalculated all four shares. This aligns therapy with the two-year quality measures while keeping the original adjustment variables. The [CMS provider series](https://data.cms.gov/provider-summary-by-type-of-service/medicare-post-acute-care-hospice/medicare-post-acute-care-utilization-inpatient-rehabilitation-facility-by-geography-and-provider) ended at FY 2024 when we checked on December 19, 2026, so we could not repeat this comparison for FY 2024–2025.

Intervals are pointwise. We applied Benjamini–Hochberg adjustment across the 48 new comparisons in the [full results](../data/processed/mode_mix_post_audit/measurement_checks.csv), including payment only in the minutes-per-stay check. Each annual Model A retained its original 12-test adjustment. The discharge association met the 5% threshold in every check. For readmission, only the later period met that threshold. The earlier two-year estimate had an adjusted p value of 0.180.

### Functional form and payment

We fit restricted cubic splines with knots at 0%, 5%, 15% and 30% of group or concurrent minutes. Joint tests of the two nonlinear terms gave Holm-adjusted p values of 0.782 for discharge, 0.437 for readmission and 0.782 for payment. Sparse observations at some shares limit the precision of local contrasts.

Payment residuals were right-skewed. A Gamma model with a log link gave a difference of −$17 per stay (95% CI −$324 to $291) for the 10-point contrast. Payment estimates in the source regression tables are in thousands of dollars. We multiplied by 1,000 before rounding for publication.

## How much did therapy mix explain?

**Table S2b. Additional variation explained by therapy shares in 938 facilities**

| FY 2024 outcome | R² without therapy shares | R² with all four | Mode added last (pp) | Discipline added last (pp) |
|---|---:|---:|---:|---:|
| Community discharge | 29.00% | 30.92% | 1.912 | 0.007 |
| Readmission | 34.42% | 36.39% | 1.648 | 0.230 |
| Payment | 24.35% | 24.54% | 0.005 | 0.185 |

Each of the last two columns shows the gain in ordinary R², in percentage points, after including the other pair of shares. The two gains need not sum to the joint gain. The [model comparisons](notes/model_a_diagnostics.md#incremental-explained-variation) examine why the gains varied across outcomes and settings.

In [separate regressions by setting](notes/setting_heterogeneity.md#why-did-mode-add-more-information-in-freestanding-hospitals), the FY 2024 discharge RMSE from leave-one-facility-out validation fell from 4.185 to 4.070 percentage points in freestanding hospitals and rose from 4.668 to 4.691 in hospital units when we added both mode shares. The group or concurrent share alone gave an RMSE of 4.071 in freestanding hospitals. The direction of the change in error was similar in FY 2022.

## Setting and period comparisons

We estimated the difference in slopes from a single model containing an interaction between facility setting and the group or concurrent share. We used the joint coefficient covariance for each contrast. We kept the other adjustment slopes common to both settings. Adding a second interaction with log stays allowed the slope to change with volume at the same rate in both settings. Centering at 300 stays set the reference for the two slopes.

In FY 2024 the discharge slopes were 1.21 points in freestanding hospitals (95% CI 0.70 to 1.73) and 0.14 in hospital units (−0.51 to 0.78). We applied Holm adjustment to the three exploratory tests of interaction with setting. Adjusted p values were 0.013 for discharge, 0.281 for readmission and 0.763 for payment.

![Group or concurrent therapy shares by setting and differences in discharge slopes across specifications](../reports/figures/setting_heterogeneity.png)

*Figure S1. Panel A shows the distribution of group or concurrent therapy shares by setting. Panel B shows the hospital unit slope minus the freestanding slope per 10 percentage points of therapy share. Bars are pointwise 95% confidence intervals. The final row includes 200 facilities with 230–443 Medicare stays.*

All models already adjusted for log stays. Allowing the slope to vary with volume reduced the estimated setting gap from −1.07 points (95% CI −1.80 to −0.35) to −0.48 (−1.32 to 0.36). The change itself was imprecise (+0.59, −0.19 to 1.38). These results leave the separate contributions of volume and setting uncertain.

Figure S1 also shows fits limited to positive shares, links passing the name check and the intersection of the two settings’ 10th to 90th percentile ranges of stay volume. The common curvature model used the same nonlinear terms in both settings. With separate curves, the estimated setting difference for a change from 5% to 10% was −1.55 points (95% CI −2.59 to −0.51). This five-point comparison was exploratory.

**Table S3. Community discharge estimates across periods**

| Sample | FY | Facilities | Overall slope | Setting difference | With volume interaction |
|---|---:|---:|---:|---:|---:|
| Full | 2022 | 825 | 1.12 (0.73, 1.51) | −0.93 (−1.67, −0.19) | −1.04 (−2.18, 0.10) |
| Full | 2024 | 938 | 0.90 (0.51, 1.30) | −1.07 (−1.80, −0.35) | −0.48 (−1.32, 0.36) |
| Shared | 2022 | 748 | 1.24 (0.79, 1.69) | −0.87 (−1.60, −0.15) | −0.76 (−1.90, 0.38) |
| Shared | 2024 | 748 | 1.02 (0.58, 1.47) | −0.72 (−1.77, 0.32) | −0.12 (−1.27, 1.03) |

*Values are percentage points per 10 points of therapy share with pointwise 95% intervals. The last two columns give the hospital unit slope minus the freestanding slope. All models adjust for log stays.*

We paired FY 2022 utilization with the September 25, 2024 release. We rebuilt the crosswalk, impairment profiles and eligible sample for that period. The shared subset required the same utilization identifier, original certification number, state and setting in both periods. It included 437 hospital units. We compared separate cross-sectional models. Table S3b examines relative fit in the matched sample.

**Table S3a. Contribution of each interaction to the discharge model**

| FY and sample | Adjusted R², common slope | Setting interaction | Volume interaction | Both | Partial R², setting added last | Partial R², volume added last |
|---|---:|---:|---:|---:|---:|---:|
| 2022 full | 0.2334 | 0.2375 | 0.2341 | 0.2366 | 0.457% | 0.012% |
| 2024 full | 0.2517 | 0.2568 | 0.2587 | 0.2586 | 0.096% | 0.353% |
| 2022 shared | 0.2492 | 0.2522 | 0.2505 | 0.2512 | 0.247% | 0.013% |
| 2024 shared | 0.2444 | 0.2457 | 0.2490 | 0.2479 | 0.006% | 0.436% |

The first four estimates in each row are adjusted R² values for models with the same facilities and covariates. Each partial R² is the percentage reduction in residual sum of squares when the indicated interaction enters a model that already contains the other interaction. The two single-interaction models had the same number of coefficients. In the full samples, their ordering persisted after each of 51 state deletions in each year. [Fit by year and sample](../data/processed/mode_mix_post_audit/period_fit.csv)

As a separate FY 2024 check, we allowed each of 96 observed combinations of state and setting to have its own intercept. Adding the volume interaction changed the gap from −1.15 to −0.56 points. The estimate moved by +0.59 points (95% CI −0.13 to 1.32), and the interval half-width increased by 0.06 points. We estimated the [paired change](notes/setting_heterogeneity.md#why-did-the-interval-cross-zero) as a linear contrast in the joint model conditional on the observed predictors. All comparisons were exploratory.

**Table S3b. Change in relative fit among matched facilities**

| Sample | FY 2022 gap (pp) | FY 2024 gap (pp) | Change (approximate 95% interval) |
|---|---:|---:|---:|
| All 748 pairs | −0.234 | +0.429 | +0.663 (−0.356 to +1.682) |
| 718 pairs with stay ratios from 0.5 to 2 | +0.154 | +0.364 | +0.210 (−0.865 to +1.286) |

We expressed the residual sum of squares for the setting interaction model minus that for the volume interaction model as a percentage of the common-slope model’s residual sum of squares. This puts both gains on the same scale. Positive gaps favor the volume interaction. We paired the state deletions across periods for jackknife inference.

Among all pairs, the mean contributions to the change across 24 replacement orders were +0.484 pp for stay volume, +0.263 for therapy shares, −0.116 for the remaining covariates and +0.032 for the discharge rate. All four intervals included zero. The restriction uses observed changes in both years and was chosen after reviewing the data. [Decomposition, uncertainty and alternative restrictions](notes/period_check.md#why-did-the-ranking-reverse)

**Table S3c. Changes in risk and therapy mix, FY 2022 to FY 2024**

| Facilities | n | Change in mean HCC risk score | Change in group or concurrent share (pp) | Both increased |
|---|---:|---:|---:|---:|
| Large change in stays, FY 2022 certification in archive | 22 | +0.540 | +4.63 | 22 |
| Large change in stays, earlier certification | 8 | −0.015 | +0.02 | 1 |
| Remaining pairs | 718 | +0.030 | +0.01 | 201 |

Values are medians of paired facility changes. A large change means the ratio of FY 2024 to FY 2022 stays was above 2 or below 0.5. Three of the 22 historical certification dates differed in the newer release. The pattern persisted among the 19 with consistent dates. The [four-year analysis](notes/volume_history.md) compares distinct beneficiaries, stays per person and certification timing. These post hoc checks cannot establish opening dates or explain changes in individual care.

### Changes within facilities

[Figure 1 in the paper](manuscript.md#changes-within-facilities) compares annual estimates with first differences for the same 748 facilities. We paired state deletions to estimate uncertainty in the difference between annual slopes.

**Table S3d. Group or concurrent therapy and both quality rates**

| Comparison | Facilities | Community discharge (pp) | Readmission (pp) |
|---|---:|---:|---:|
| FY 2022, full sample | 825 | +1.121 [0.732, 1.509] | +0.084 [0.002, 0.167] |
| FY 2024, full sample | 938 | +0.904 [0.513, 1.295] | +0.153 [0.087, 0.218] |
| FY 2022, matched | 748 | +1.241 [0.794, 1.687] | +0.076 [−0.012, 0.164] |
| FY 2024, matched | 748 | +1.025 [0.581, 1.468] | +0.158 [0.066, 0.249] |
| First differences | 748 | +0.721 [0.088, 1.353] | +0.065 [−0.111, 0.242] |

All estimates use the 10-point scale and pointwise 95% intervals. The first four rows compare facilities in a single year. The last row relates changes in therapy mix to changes in rates. Its raw p values were 0.026 and 0.460, respectively. Adjustment for the eight longitudinal tests gave 0.210 and 0.736.

The 21 facilities with absolute share changes of at least 10 points accounted for 43.9% of the residual variation in that change after adjustment. Excluding them gave discharge and readmission estimates of +0.837 and +0.015 pp. Restricting the analysis to 686 facilities with matching certification dates before FY 2022 gave +0.572 and +0.071 pp. The [longitudinal analysis](notes/longitudinal.md) reports all six checks, the distribution of changes and paired differences between the two annual slopes.

## Additional checks after the main analysis

### Why the common slope is closer to the freestanding slope

Each facility has equal weight in the regression loss. The common slope need not equal the average of the setting slopes weighted by facility counts. The two models used the same 938 facilities, covariates and state effects. The only added column was the product of therapy share and the hospital unit indicator.

**Table S4. Decomposition of the FY 2024 common slope**

| Setting | Facilities | Sample share | Slope weight | Discharge slope |
|---|---:|---:|---:|---:|
| Freestanding | 375 | 39.98% | 71.45% | 1.211 |
| Hospital unit | 563 | 60.02% | 28.55% | 0.136 |

*Slopes give percentage points of successful community discharge per 10 points of group or concurrent therapy. The weights are specific to this design and sample. They do not estimate a share of patients, a share of benefit or a share of explained variance.*

Let x be the therapy share in ten-point units and u the unit indicator. Regress x times u on all the original Model A columns, including x. Its coefficient on x is 0.28547. By linearity, the common slope equals the freestanding slope plus 0.28547 times the difference between the unit and freestanding slopes. This gives 0.904 points. The same identity recovers the readmission and payment coefficients because all three models share the same design. The two slopes come from one interaction model with common adjustment coefficients.

### Suppressed beneficiary counts

CMS suppressed the percentage of dually eligible beneficiaries at 89 facilities and the percentage with a rural mailing ZIP code at 397. We varied the working count for each field independently between one and ten, keeping all impairment assumptions, flags and sample membership fixed. The four combinations test sensitivity to specific substitutions. They do not bound the possible bias.

**Table S5. Estimates under alternative beneficiary counts**

| Dual count | Rural count | Discharge | Readmission | Payment |
|---|---:|---:|---:|---:|
| 5 | 5 | 0.904 | 0.153 | −23 |
| 1 | 1 | 0.906 | 0.153 | −23 |
| 1 | 10 | 0.897 | 0.153 | −21 |
| 10 | 1 | 0.916 | 0.152 | −25 |
| 10 | 10 | 0.909 | 0.152 | −24 |

*Units match Table S1. The first row is Model A. The accompanying code prints each pointwise interval and checks all 12 original coefficients, standard errors and p values.*

## Reproduction and evidence sources

### Analytical workflow

We used only public CMS aggregates. The main analysis combines FY 2024 utilization and the September 2026 facility release. The Conditions file has no observation dates by row. We cannot verify that its patient mix covers precisely the same stays as the utilization file. The two additional FY 2022 downloads are listed in the earlier period analysis. The [volume analysis](notes/volume_history.md#reproduction) adds FY 2021 and FY 2023 utilization files. Keep each file under its documented name.

Run [`python run.py`](../README.md#reproduce-the-analysis) to verify the downloads, clean the data, build the database and fit the models. The script checks all nine fits against a second implementation. Each [follow-up](../data/processed/README.md#local-runs) reads the main tables from `outputs/` and saves its results in the same folder. The quality measure codes are `I_019_02_DTC_RS_RATE` and `I_017_01_PPR_PD_RSRR`.

For Table 1, select the identical facility identifiers across the three Model A samples. Calculate medians within the whole sample and each setting. Multiply the scaled group share by ten and the other three scaled shares by five to recover percentages. For Table 2, use the 12 primary estimates. For Tables S1–S3, use the model comparisons, sensitivity results and earlier period estimates in the repository. For Table S3a, use the adjusted R² columns in `period_fit.csv` and multiply each partial R² by 100. Table S3b uses the gaps in `period_volume.csv` and the total change rows in `period_decomposition.csv`. Table S3c uses `volume_history.csv` and `volume_mix.csv`. Table S3d uses `period_models.csv` and `first_differences.csv`. Tables S4 and S5 use the same Model A sample. The supplement includes runnable Python code for both checks.

### Literature search

On December 14, 2026 we searched the web for PubMed and PubMed Central records and reviewed CMS documentation. Search terms combined “inpatient rehabilitation” with “group therapy”, “concurrent therapy”, “therapy time”, “community discharge”, “potentially preventable readmission”, “freestanding” and “Medicare”. We also searched for studies using the public utilization files. We checked article identifiers and bibliographic details against PubMed or Europe PMC.

We selected studies that helped distinguish comparisons of treatment modes, time by discipline, facility outcomes and referral patterns. We excluded studies confined to skilled nursing facilities. This was a targeted review of published reports and abstracts. It cannot establish priority for this question.

### Repository files

[Main workflow](../README.md#reproduce-the-analysis) · [Study design and code for descriptive statistics](study_design.md) · [Primary estimates](../data/processed/mode_mix_post_audit/primary_12.csv) · [Model comparisons](../data/processed/mode_mix_post_audit/all_36_estimates.csv) · [Selection and weighting](notes/selection_weighted_regression.md) · [Influence](notes/model_a_diagnostics.md) · [Linkage and volume](notes/model_a_robustness.md) · [Payment](notes/payment_gamma_sensitivity.md) · [Curvature](notes/group_share_nonlinearity.md) · [Setting contrasts](notes/setting_heterogeneity.md) · [Earlier period](notes/period_check.md)

<details>
<summary>Recreate Table 1 from the validated Model A run</summary>

Run this from the project root after the main analysis. The output contains only aggregate values. The same run supplies the [setting counts](../data/processed/mode_mix_post_audit/setting_support.csv) after the setting analysis.

```python
from src.cohort import load_inputs

cohort, members, _ = load_inputs()
ids = members.loc[members.model == "A_complete_composition"].groupby("outcome").ccn.agg(set)
assert ids["DTC"] == ids["RSRR"] == ids["PAY"]
s = cohort.loc[sorted(ids["DTC"])].copy()
cols = ["group10", "cotreat5", "pt5", "slp5"]
s[cols] = s[cols] * [10, 5, 5, 5]
values = ["tot_epsd_stay_cnt", "age", "risk", *cols, "i_019_02_dtc_rs_rate",
          "i_017_01_ppr_pd_rsrr", "std_pay_per_stay"]
for setting, group in [("All", s), ("Freestanding", s[s.unit == 0]), ("Hospital unit", s[s.unit == 1])]:
    print(setting, len(group), int(group.for_profit.sum()), group.for_profit.mean())
    print(group[values].median())
```
</details>

<details>
<summary>Reproduce Tables S4 and S5 and verify the original model estimates</summary>

Run from the repository root after the main analysis. Prints aggregate output only. The last two columns of the sensitivity output are pointwise 95% confidence limits.

```python
from itertools import product
import numpy as np
import pandas as pd
import statsmodels.api as sm

from src.cohort import load_inputs

cohort, members, primary = load_inputs()
keys = members[members.model == "A_complete_composition"].groupby("outcome").ccn.agg(set)
assert keys["DTC"] == keys["RSRR"] == keys["PAY"]
s = cohort.loc[sorted(keys["DTC"])].copy()
outcomes = {"DTC": "i_019_02_dtc_rs_rate", "RSRR": "i_017_01_ppr_pd_rsrr", "PAY": "std_pay_k"}
terms = ["group10", "cotreat5", "pt5", "slp5", "for_profit", "government", "physician",
         "unit", "risk", "age", "dual10", "rural10", "dual_suppressed", "rural_suppressed", "log_stays"]
imp = sorted(c for c in s if c.startswith("imp10_"))
assert len(imp) == 7
states = pd.get_dummies(s.state, dtype=float)
x = pd.concat([s[terms + imp], states], axis=1)
assert np.linalg.matrix_rank(x) == x.shape[1]

# Regress the omitted interaction on all main model columns.
interaction = x.group10 * s.unit
w = sm.OLS(interaction, x).fit().params.group10
print("Slope weights", 1 - w, w)
for key, outcome in outcomes.items():
    fit = sm.OLS(s[outcome], x.assign(interaction=interaction)).fit()
    free = fit.params.group10
    unit = free + fit.params.interaction
    pooled = (1 - w) * free + w * unit
    np.testing.assert_allclose(pooled, primary.loc[(key, "group10"), "coef"], atol=1e-8, rtol=0)
    print(key, free, unit, pooled)

# Vary the working beneficiary counts, keeping the impairment rule fixed.
assert s.bene_dstnct_cnt.gt(0).all()
rows = []
for dual, rural in [(5, 5), *product((1, 10), repeat=2)]:
    z = x.copy()
    for label, count in [("dual", dual), ("rural", rural)]:
        mask = s[label + "_suppressed"].eq(1)
        z.loc[mask, label + "10"] = 10 * count / s.loc[mask, "bene_dstnct_cnt"]
    for key, outcome in outcomes.items():
        fit = sm.OLS(s[outcome], z).fit(cov_type="cluster", cov_kwds={"groups": s.state}, use_t=True)
        if (dual, rural) == (5, 5):
            for term in terms[:4]:
                ref = primary.loc[(key, term)]
                np.testing.assert_allclose([fit.params[term], fit.bse[term], fit.pvalues[term]],
                                           [ref.coef, ref.se, ref.p], atol=1e-8, rtol=0)
        scale = 1000 if key == "PAY" else 1
        rows.append([dual, rural, key, scale * fit.params.group10, *(scale * fit.conf_int().loc["group10"])])
print(pd.DataFrame(rows, columns=["dual", "rural", "outcome", "estimate", "low", "high"]).to_string(index=False))
```
</details>
