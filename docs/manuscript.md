# Therapy mix and outcomes in US inpatient rehabilitation

[Study overview](../README.md) · [Supplement](manuscript_supplement.md) · [Study design and data sources](study_design.md)

## Abstract

**Objective.** We examined whether therapy delivery and discipline mix were associated with successful community discharge, potentially preventable readmission and Medicare payment.

**Methods.** We compared 938 facilities in fiscal year (FY) 2024 and 825 in FY 2022 using Medicare data. We adjusted for patient mix, facility characteristics and state, then examined changes within 748 facilities observed in both periods.

**Results.** In FY 2024, a 10-percentage-point higher share of group or concurrent therapy was associated with a 0.90-point higher discharge rate (95% CI 0.51 to 1.30) and a 0.15-point higher readmission rate (0.09 to 0.22). The estimated difference in standardized payment was −23 dollars per stay (−353 to 306). Only the discharge association met the 5% false discovery rate threshold in both periods. None of the eight tests of change met that threshold.

**Conclusion.** Facilities that devoted a larger share of therapy time to group or concurrent sessions had higher community discharge rates. Whether changing that share improves outcomes remains uncertain.

## Introduction

Rehabilitation facilities vary in how often clinicians treat several patients at once [1, 2]. A stroke trial found no clear difference in self-reported mobility between group and individual training at comparable doses [3]. Other studies have linked time with each discipline to functional recovery [4] and documented variation in discharge, readmission and referral patterns [5–7].

We examined how therapy mix related to community discharge, readmission and payment across US facilities. We then asked whether changes in therapy mix tracked changes in quality at the same facilities.

## Methods

### Data and measures

We linked Medicare fee-for-service utilization with facility, condition and quality records from the Centers for Medicare & Medicaid Services (CMS) [8, 9]. We used certification numbers and a [crosswalk for hospital units](study_design.md#source-files). We paired FY 2024 utilization and payment with FY 2024–2025 quality rates, and FY 2022 utilization and payment with FY 2022–2023 rates.

An earlier analysis divided minutes from the first two weeks by days across the full stay [8]. After reviewing those results, we identified the mismatch and [revised the question](study_design.md#decisions-that-shaped-the-current-study). This exploratory study uses shares of all therapy minutes recorded in the first two weeks at each facility.

We measured delivery mode and discipline together. CMS combines group and concurrent sessions in the public file [12, 13]. Co-treatment involves clinicians from different disciplines treating one patient together. Higher shares of either mode correspond to less individual therapy. Higher physical therapy (PT) or speech-language pathology (SLP) shares correspond to less occupational therapy (OT), holding the other modeled shares fixed.

Successful community discharge required returning home, with or without home health care, and surviving 31 days without an unplanned acute or long-term care hospital admission [10]. The readmission measure counted potentially preventable hospital readmissions within 30 days of discharge [11]. CMS risk-standardized both rates. We divided standardized Medicare payments by stays.

### Statistical analysis

Model A gave each facility equal weight. We fit separate linear regressions for each outcome with state fixed effects, setting, ownership, log Medicare stays, mean age and risk score, dual eligibility, rural residence, suppression indicators and seven impairment shares [13]. We compared the additional variation explained by mode and discipline by adding each pair of shares last.

We matched facilities on utilization identifier, certification number, state and setting. We regressed changes in each quality rate on changes in the four shares and time-varying covariates. This removes stable, additive facility differences.

We used state-clustered standard errors (CR1, 51 clusters) and pointwise 95% confidence intervals with 50 degrees of freedom. We applied Benjamini–Hochberg adjustment separately to each year's 12 tests, the eight tests of change and the 48 exploratory [measurement checks](manuscript_supplement.md#therapy-minutes-observed-rates-and-timing).

## Results

### Facilities and treatment patterns

Of 1,165 facilities in FY 2024, 1,077 linked to CMS Provider Data. The same 938 had complete data for all three models. Group or concurrent therapy accounted for a median of 15.80% of minutes in freestanding hospitals and 0.13% in hospital units.

**Table 1. FY 2024 facility characteristics**

| Characteristic | All | Freestanding | Hospital units |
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

*Values are medians of facility summaries unless shown as counts.*

### Adjusted associations

Only the associations of group or concurrent therapy with discharge and readmission met the adjusted threshold (Table 2). The co-treatment interval for readmission excluded zero, but the adjusted p value was 0.053. All payment intervals included zero.

**Table 2. FY 2024 adjusted differences (95% CI) across 938 facilities**

| Higher share | Discharge (pp) | Readmission (pp) | Payment per stay (USD) |
|---|---:|---:|---:|
| Group or concurrent (+10 pp) | 0.904 (0.513 to 1.295) | 0.153 (0.087 to 0.218) | −23 (−353 to 306) |
| Co-treatment (+5 pp) | −0.289 (−0.877 to 0.298) | 0.092 (0.020 to 0.165) | 41 (−444 to 525) |
| PT (+5 pp) | −0.069 (−0.662 to 0.524) | −0.090 (−0.227 to 0.048) | 89 (−459 to 637) |
| SLP (+5 pp) | −0.004 (−0.401 to 0.394) | −0.072 (−0.174 to 0.030) | 246 (−256 to 748) |

*pp = percentage points. Reference categories are individual therapy for mode and OT for discipline.* [All 12 adjusted p values](../data/processed/mode_mix_post_audit/primary_12.csv)

The four shares increased the proportion of discharge variation explained from 29.00% to 30.92%. Adding mode last increased R² by 1.91 percentage points. Adding discipline last increased it by 0.007 points. The [gain from mode](manuscript_supplement.md#how-much-did-therapy-mix-explain) was concentrated in freestanding hospitals.

For group or concurrent therapy, the discharge estimate was 0.91 points after adjustment for minutes per stay and 0.99 using observed rates. [Separate checks for selection and certification date](manuscript_supplement.md#sensitivity-analyses) gave similar estimates.

### Earlier reporting period

Among 825 facilities in FY 2022, the discharge estimate was 1.12 points (95% CI 0.73 to 1.51). [Pooling FY 2022 and 2023 minutes](manuscript_supplement.md#therapy-minutes-observed-rates-and-timing) to match the quality window gave 1.11 points. FY 2025 minutes were unavailable for the later period.

The FY 2022 readmission estimate was 0.084 points (adjusted p = 0.274). In matched facilities, the difference between periods was uncertain (0.082 points, paired state jackknife 95% CI −0.011 to 0.174).

### Changes within facilities

The median absolute change in group or concurrent share was 0.64 percentage points. Only 21 of 748 facilities changed by at least 10 points. A 10-point greater increase in share corresponded to a 0.72-point greater change in discharge (adjusted p = 0.210) and a 0.07-point greater change in readmission (adjusted p = 0.736).

![Discharge estimates were positive in both periods. The last row shows the less precise estimates for changes within facilities.](../reports/figures/longitudinal.png)

*Figure 1. The first four rows compare facilities within each period. The final row compares changes at the same facilities. Bars show pointwise 95% confidence intervals.* [Estimates and sensitivity analyses](manuscript_supplement.md#changes-within-facilities)

## Discussion

The discharge association recurred across periods, yet few facilities changed their therapy mix enough to assess a 10-point shift directly. Measurement error matters particularly when changes are small. Referral patterns, baseline function and coding may also change over time.

Differences in how facilities organize care could contribute to the association. Freestanding hospitals generally reported more stays and more group or concurrent therapy. The estimated difference in discharge slopes between settings [narrowed after allowing slopes to vary with volume](manuscript_supplement.md#setting-and-period-comparisons). Small hospital units were disproportionately excluded for missing impairment data, limiting generalizability.

The two quality measures covered different numbers of eligible stays in 916 of 938 facilities. Their follow-up periods and admission criteria also differ. Facility averages cannot establish whether patients who went home later returned to hospital or which therapy they received. Standardized payments measure Medicare spending and cannot establish delivery costs.

## Conclusions

Higher group or concurrent therapy shares were associated with higher community discharge rates in both periods. The evidence is insufficient to recommend changing therapy mix to improve patient outcomes.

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
