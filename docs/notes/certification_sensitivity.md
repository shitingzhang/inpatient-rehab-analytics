# Do both associations persist in facilities certified before FY 2024?

Yes. Among 912 facilities with evidence of earlier certification, a 10-percentage-point higher group or concurrent therapy share was associated with **0.95 percentage points higher successful community discharge** and **0.16 points higher potentially preventable readmission**. Both estimates were close to the original results for 938 facilities.

The [earlier volume analysis](volume_history.md) found that certification history affected the relative fit of two discharge interaction models. Here we returned to the full FY 2024 Model A cohort and its common slopes. We did not require a match to FY 2022 or select facilities by subsequent volume change.

## How we identified recent certifications

We matched the original certification number to the September 2024 and September 2026 CMS directories. Dates agreed for 895 facilities, differed for 31 and were available only in the newer directory for 12. The newer release assigned 28 facilities dates after FY 2024, even though all 28 had FY 2023 utilization records. We used the earliest available date as evidence of certification. It cannot establish the opening date or continuous operation.

Of 938 facilities, 912 had a date before October 1, 2023. The earliest date fell within FY 2024 for 25. One had only a later date. We excluded these 26 in the main sensitivity analysis. Excluding just the 25 retained 913 facilities. As a separate check, we matched utilization IDs and states to FY 2023. That check also retained 913 facilities, with different membership.

## Results

Each row uses the same four therapy shares, patient mix, ownership, setting, log Medicare stays, state fixed effects and equal facility weights as [Model A](../study_design.md). The estimates compare a 10-point higher group or concurrent share with a 10-point lower individual share, holding the other predictors fixed. Values are percentage points with pointwise 95% intervals using CR1 standard errors clustered across 51 state groups.

| FY 2024 sample | Facilities | Community discharge | Potentially preventable readmission |
|---|---:|---:|---:|
| Original Model A | 938 | +0.904 [0.513, 1.295] | +0.153 [0.087, 0.218] |
| Certified before FY 2024 | 912 | +0.949 [0.573, 1.326] | +0.161 [0.093, 0.229] |
| Exclude only FY 2024 dates | 913 | +0.947 [0.570, 1.324] | +0.161 [0.092, 0.229] |
| Certified before FY 2023 | 855 | +1.016 [0.606, 1.427] | +0.162 [0.090, 0.234] |
| Certified before FY 2022 | 818 | +1.014 [0.604, 1.424] | +0.153 [0.084, 0.222] |
| Identical dates before FY 2022 in both directories | 807 | +1.003 [0.588, 1.418] | +0.159 [0.088, 0.230] |
| Before FY 2024 in the newer directory alone | 886 | +0.931 [0.540, 1.322] | +0.161 [0.091, 0.231] |
| Exclude FY 2022 dates in the archive alone | 901 | +0.893 [0.503, 1.283] | +0.150 [0.084, 0.216] |
| Positive FY 2023 stays under the same ID and state | 913 | +0.969 [0.594, 1.345] | +0.157 [0.091, 0.223] |

The archive-only FY 2022 exclusion removes all 37 such facilities in the 938-facility cohort, including those outside the earlier matched analysis. Using only the newer directory excludes some facilities with earlier records. Both checks preserve the direction of the main results.

### How much did the estimates change?

Restricting the sample to the 912 facilities changed the discharge coefficient by **+0.045 pp** (approximate 95% interval −0.024 to +0.115) and the readmission coefficient by **+0.008 pp** (−0.003 to +0.019). We omitted the same state group in each model, recomputed the difference for all 51 deletions and used a jackknife standard error with a t critical value on 50 degrees of freedom. The intervals do not establish that either association grew stronger. They also do not prove equivalence.

### What about the other therapy shares?

We repeated all 12 Model A comparisons in each sample and applied Benjamini–Hochberg separately within each set of 12. Both group or concurrent rate associations had q < 0.001 in every sample. For co-treatment, the readmission estimate per five points was +0.092 (q = 0.053) in the full cohort, +0.096 (q = 0.045) among the 912 and +0.074 (q = 0.154) among the 807 with identical pre-FY 2022 dates. Its classification depended on the restriction. Neither physical therapy nor speech-language pathology met the 5% threshold for either rate.

These were exploratory refits using overlapping samples. The q values do not adjust across the different restrictions. The original 12 primary tests are unchanged. The [two CMS outcomes](../study_design.md#how-the-two-quality-measures-differ) have different definitions and eligible stays. Facility-level associations cannot establish how changing therapy would affect individual patients.

## Reproduction

Run [the main analysis](../../README.md#reproduce-the-analysis) with the original FY 2024 inputs. Save the [September 2024 directory archive](https://data.cms.gov/provider-data/sites/default/files/dataset-archives/theme/inpatient-rehabilitation-facilities/inpatient-rehabilitation-facilities_2024-09-25.zip) as `data/raw/irf24.zip` and [FY 2023 Medicare utilization](https://data.cms.gov/sites/default/files/2025-08/5fc9b0e0-f756-4b7d-b896-29e91c152cfb/RY_2025_RY_25_PAC_PUF_IRF_2023_main_final_unformatted.csv) as `data/raw/pac23.csv`. Run `python -m src.supplementary.certification_sensitivity`. The [script](../../src/supplementary/certification_sensitivity.py) checks file hashes and reproduces the 12 original results before saving [local results](../../data/processed/README.md#local-runs). The additional FY 2021 and FY 2022 utilization files are unnecessary for this check.

[Directory date counts](../../data/processed/mode_mix_post_audit/certification_dates.csv) · [All refits](../../data/processed/mode_mix_post_audit/certification_refits.csv) · [Paired changes](../../data/processed/mode_mix_post_audit/certification_changes.csv)
