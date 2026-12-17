# Therapy mix and outcomes in US inpatient rehabilitation facilities

[Study overview](../README.md) · [Supplementary methods and results](manuscript_supplement.md) · [Study design and data sources](study_design.md)

## Abstract

**Objective.** We examined how the mode and discipline of therapy related to community discharge, potentially preventable readmission and standardized Medicare payment per stay.

**Methods.** We compared 938 facilities in fiscal year (FY) 2024 and repeated the analysis in 825 facilities in FY 2022. Each year of therapy data was linked to two years of quality measures. We adjusted for facility characteristics and patient mix and examined changes in both quality rates at 748 facilities observed in both periods.

**Results.** In FY 2024, facilities with a 10-percentage-point higher share of group or concurrent therapy had higher rates of successful community discharge (0.90 percentage points, 95% CI 0.51 to 1.30) and readmission (0.15, 0.09 to 0.22). The estimated payment difference was −23 dollars per stay (−353 to 306). In FY 2022, only the discharge association met the 5% false discovery rate threshold. No association between changes in therapy mix and changes in quality rates met that threshold.

**Conclusion.** Facilities with a higher share of group or concurrent therapy had higher community discharge rates in both periods. Whether increasing this share within a facility improves discharge rates remains uncertain.

## Introduction

Rehabilitation teams decide how much time patients spend in individual or shared sessions and how to divide therapy time among disciplines. Facilities with similar amounts of therapy may differ in both respects.

Use of group therapy varies across rehabilitation centers treating spinal cord and traumatic brain injuries [1, 2]. A randomized stroke trial found no clear difference in self-reported mobility between group and individual task training at comparable doses [3]. Other work has related time with each discipline to functional recovery after stroke [4]. Medicare studies also describe differences across facilities in discharge, readmission and referral patterns [5–7].

We asked whether facilities with different therapy mixes also differed in quality rates and payment. We then examined whether the associations recurred in an earlier period and whether changes in therapy mix tracked changes in quality at the same facilities.

## Methods

### Data sources and study population

We linked FY 2024 Medicare fee-for-service utilization to three Centers for Medicare & Medicaid Services (CMS) files released September 23, 2026 [8, 9]. We used CMS Certification Numbers and a crosswalk for hospital units. Quality rates covered October 2023 through September 2025. For FY 2022, we used the September 25, 2024 release with quality rates for October 2021 through September 2023. Utilization covered only the first year of each quality period.

### Therapy measures

An earlier analysis divided therapy minutes recorded in the first two weeks by days across the full stay [8]. We identified this mismatch after reviewing the results. We therefore conducted an exploratory analysis using shares of minutes recorded over the same two weeks.

We summed minutes across physical therapy (PT), occupational therapy (OT) and speech-language pathology (SLP) at each facility. Patients with more recorded minutes contributed more to this total. The assessment distinguishes group from concurrent therapy [12], but the public file combines them [13]. In co-treatment, clinicians from different disciplines treat the same patient together.

Each model included four shares of total therapy minutes. We compared a 10-percentage-point higher group or concurrent share or a five-point higher co-treatment share with an equal reduction in individual therapy. A five-point higher PT or SLP share corresponded to a five-point lower OT share. Other included shares were held fixed. Total minutes could differ.

### Outcomes

Successful community discharge required discharge home with or without home health care and survival for 31 days without an unplanned acute or long-term care hospital admission [10]. The second measure captured potentially preventable readmissions within 30 days of discharge [11]. Both CMS rates were risk standardized. We divided standardized Medicare payments by stays and rounded to the nearest dollar.

### Statistical analysis

Model A included facilities with complete data for the outcome, therapy shares and covariates. We fit separate linear regressions with equal facility weights and state fixed effects. We adjusted for setting, ownership, log Medicare stays, mean age, mean Hierarchical Condition Category risk score, shares of beneficiaries with dual Medicare and Medicaid eligibility or rural ZIP codes, suppression flags for both shares and seven impairment shares [13].

We repeated each annual comparison in facilities with the same utilization identifier, certification number, state and setting across periods. In these facilities we regressed changes in each rate from FY 2022 to FY 2024 on changes in the four shares and time-varying covariates, with an intercept. This removed additive facility differences that were constant over time.

We calculated pointwise 95% confidence intervals using state-clustered standard errors with a finite-sample correction (CR1, 51 clusters, 50 degrees of freedom). We applied the Benjamini–Hochberg procedure at 5% separately to the 12 two-sided tests in each annual analysis and the eight tests of change. Exploratory analyses examined selection, certification history and variation by setting and volume ([Supplement](manuscript_supplement.md)).

## Results

### Facilities and treatment patterns

Of 1,165 facilities in the FY 2024 utilization file, 1,077 linked to Provider Data. Before requiring complete impairment profiles, 1,063 facilities were eligible for each rate and 1,065 for payment. The same 938 facilities entered all three models. Group or concurrent therapy accounted for more than 10% of minutes at 233 of 375 freestanding hospitals and 43 of 563 hospital units.

**Table 1. Facility characteristics by setting**

| Characteristic | All facilities | Freestanding | Hospital units |
|---|---:|---:|---:|
| Facilities | 938 | 375 | 563 |
| For profit, n (%) | 432 (46.1) | 316 (84.3) | 116 (20.6) |
| Medicare stays | 281.5 | 668 | 177 |
| Mean age, years | 78 | 78 | 77 |
| Mean CMS risk score | 2.40 | 2.46 | 2.34 |
| Group or concurrent, % | 2.07 | 15.80 | 0.13 |
| Co-treatment, % | 0.025 | 0.035 | 0.011 |
| Physical therapy, % | 44.97 | 44.74 | 45.19 |
| Speech-language pathology, % | 9.92 | 9.87 | 9.94 |
| Community discharge, % | 68.07 | 68.72 | 67.60 |
| Potentially preventable readmission, % | 9.36 | 9.79 | 9.14 |
| Payment per stay, dollars | 24,568.50 | 24,295 | 24,961 |

*Values are medians of facility summaries unless reported as counts. Both quality rates are risk standardized. Payments are standardized.*

### Adjusted associations

Facilities with a 10-percentage-point higher share of group or concurrent therapy had discharge rates 0.90 points higher and readmission rates 0.15 points higher after adjustment (Table 2). Only these two associations met the 5% threshold. The payment interval included both lower and higher spending. For co-treatment and readmission, the pointwise interval excluded zero, but the adjusted p value was 0.053. All intervals for discipline shares included zero.

**Table 2. Adjusted differences for the four therapy shares in Model A**

| Outcome | Higher share | Estimate | 95% CI | Adjusted p |
|---|---|---:|---:|---:|
| Discharge | Group or concurrent | 0.904 | 0.513 to 1.295 | <0.001 |
| Discharge | Co-treatment | −0.289 | −0.877 to 0.298 | 0.564 |
| Discharge | PT | −0.069 | −0.662 to 0.524 | 0.968 |
| Discharge | SLP | −0.004 | −0.401 to 0.394 | 0.985 |
| Readmission | Group or concurrent | 0.153 | 0.087 to 0.218 | <0.001 |
| Readmission | Co-treatment | 0.092 | 0.020 to 0.165 | 0.053 |
| Readmission | PT | −0.090 | −0.227 to 0.048 | 0.469 |
| Readmission | SLP | −0.072 | −0.174 to 0.030 | 0.469 |
| Payment | Group or concurrent | −23 | −353 to 306 | 0.968 |
| Payment | Co-treatment | 41 | −444 to 525 | 0.968 |
| Payment | PT | 89 | −459 to 637 | 0.968 |
| Payment | SLP | 246 | −256 to 748 | 0.564 |

*Differences are in percentage points for rates and dollars per stay for payment. The contrast is 10 percentage points for group or concurrent therapy and five for each other share. Reference categories are individual therapy for mode and OT for discipline. Intervals are pointwise. Adjusted p values account for all 12 tests.*

Reweighting for differences in setting and volume between included and excluded facilities gave estimates of 0.87 points for discharge and 0.15 for readmission. Restricting the analysis to 912 facilities with evidence of certification before FY 2024 gave estimates of 0.95 and 0.16 points, respectively.

### Earlier reporting period

In FY 2022, 825 of 1,121 facilities met the inclusion criteria. The discharge estimate was 1.12 points (95% CI 0.73 to 1.51). The readmission estimate was smaller than in FY 2024 (0.084 points, 0.002 to 0.167, adjusted p = 0.274). Among matched facilities, the difference between the two annual readmission estimates remained uncertain (0.082 points, paired state jackknife 95% CI −0.011 to 0.174).

### Changes within facilities

Among 748 matched facilities, the median absolute change in group or concurrent share was 0.64 percentage points. Only 21 facilities changed by at least 10 points. A 10-point greater increase in share was associated with a 0.721-point greater change in discharge (95% CI 0.088 to 1.353, adjusted p = 0.210) and a 0.065-point greater change in readmission (−0.111 to 0.242, adjusted p = 0.736). None of the eight longitudinal comparisons met the adjusted threshold.

![Annual estimates were positive for discharge in both cohorts. Within facilities, changes in discharge and readmission were estimated less precisely.](../reports/figures/longitudinal.png)

*Figure 1. Adjusted differences per 10 percentage points of group or concurrent therapy. The first four rows compare facilities within each period. The final row relates changes in therapy share to changes in each rate. Bars show pointwise 95% confidence intervals. [Numerical results](manuscript_supplement.md#changes-within-facilities).*

## Discussion

The association between a higher group or concurrent share and higher community discharge rates appeared in both periods. It persisted when we restricted the FY 2024 analysis to facilities certified before that year. The readmission estimate was larger in FY 2024, but the paired comparison was too imprecise to establish whether the association changed.

Higher discharge and readmission rates at the same facilities do not imply a trade-off for individual patients. The measures used different numbers of eligible stays at 916 of 938 facilities. They also differ in follow-up and in which admissions count. Facility averages cannot tell us whether patients who went home subsequently returned to hospital or whether either outcome depended on their own therapy.

The comparison across facilities may reflect persistent differences in how rehabilitation is organized. Freestanding hospitals generally reported more stays and more group or concurrent therapy. The estimated difference in discharge slopes between settings narrowed when we allowed the association to vary with volume ([Figure S1](manuscript_supplement.md#setting-and-period-comparisons)). Limited overlap makes these influences difficult to separate.

Comparing changes removes stable facility differences, but few facilities changed their therapy mix substantially. Small changes are particularly sensitive to measurement error. Changes in referral patterns, baseline function or coding may also affect both therapy and outcomes. In addition, each two-year quality rate extends beyond the utilization year. Facilities missing impairment data were disproportionately small hospital units, limiting generalizability. Standardized payment captures Medicare spending and cannot establish the cost of delivering therapy.

## Conclusions

A greater share of group or concurrent therapy was associated with higher community discharge rates across facilities in two periods. The evidence is insufficient to recommend changing a facility’s therapy mix to improve patient outcomes.

## References

1. Zanca JM, Dijkers MP, Hsieh CH, et al. [Group therapy utilization in inpatient spinal cord injury rehabilitation](https://doi.org/10.1016/j.apmr.2012.11.049). Arch Phys Med Rehabil. 2013, 94(4 Suppl), S145–S153.

2. Hammond FM, Barrett R, Dijkers MP, et al. [Group therapy use and its impact on the outcomes of inpatient rehabilitation after traumatic brain injury: data from Traumatic Brain Injury-Practice Based Evidence Project](https://doi.org/10.1016/j.apmr.2014.11.029). Arch Phys Med Rehabil. 2015, 96(8 Suppl), S282–S292.e5.

3. Renner CIe, Outermans J, Ludwig R, et al. [Group therapy task training versus individual task training during inpatient stroke rehabilitation: a randomised controlled trial](https://doi.org/10.1177/0269215515600206). Clin Rehabil. 2016, 30(7), 637–648.

4. Foley N, McClure JA, Meyer M, et al. [Inpatient rehabilitation following stroke: amount of therapy received and associations with functional recovery](https://doi.org/10.3109/09638288.2012.676145). Disabil Rehabil. 2012, 34(25), 2132–2138.

5. Middleton A, Graham JE, Prvu Bettger J, et al. [Facility and geographic variation in rates of successful community discharge after inpatient rehabilitation among Medicare fee-for-service beneficiaries](https://doi.org/10.1001/jamanetworkopen.2018.4332). JAMA Netw Open. 2018, 1(7), e184332.

6. Malcolm MP, Middleton A, Haas A, et al. [Variation in facility-level rates of all-cause and potentially preventable 30-day hospital readmissions among Medicare fee-for-service beneficiaries after discharge from postacute inpatient rehabilitation](https://doi.org/10.1001/jamanetworkopen.2019.17559). JAMA Netw Open. 2019, 2(12), e1917559.

7. Graham JE, Prvu Bettger J, Middleton A, et al. [Effects of acute-postacute continuity on community discharge and 30-day rehospitalization following inpatient rehabilitation](https://doi.org/10.1111/1475-6773.12678). Health Serv Res. 2017, 52(5), 1631–1646.

8. Centers for Medicare & Medicaid Services. [Post-acute care and hospice provider utilization and payment public use files](https://data.cms.gov/sites/default/files/2026-08/338c40d4-05f7-4339-9ef8-0a7834fcf538/MUP_PAC_RY26_Methodology.pdf#page=15). Methodological overview. August 2026, p 15.

9. Centers for Medicare & Medicaid Services. [Inpatient rehabilitation facility data archive](https://data.cms.gov/provider-data/archived-data/inpatient-rehabilitation-facilities). September 23, 2026 and September 25, 2024 releases.

10. Centers for Medicare & Medicaid Services. [Discharge to community measure for inpatient rehabilitation facilities](https://www.cms.gov/files/document/dtc-technicalspecificationreport-irf-pdf.pdf#page=5). Technical specifications. September 2026, p 5.

11. Centers for Medicare & Medicaid Services. [Inpatient Rehabilitation Facility Quality Reporting Program claims-based measures specifications manual](https://www.cms.gov/files/document/irf-qrp-claims-based-measures-specifications-manual.pdf#page=10). December 2023, section 4.

12. Centers for Medicare & Medicaid Services. [Inpatient Rehabilitation Facility Patient Assessment Instrument](https://www.cms.gov/sites/default/files/2022-04/IRF-PAI-Version-4.0-Effective-10-01-22-Final.pdf). Version 4.0. Items O0401 and O0402.

13. Centers for Medicare & Medicaid Services. [FY 2024 inpatient rehabilitation facility utilization data dictionary](https://data.cms.gov/data-api/v1/dataset/17c8fb2d-427c-4b65-8296-200ac9a9f4a3/dictionary). Provider file.

[Supplementary methods and results](manuscript_supplement.md)
