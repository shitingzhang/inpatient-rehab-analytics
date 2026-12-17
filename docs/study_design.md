# Study design and changes to the analysis

We examined how facilities differed in successful community discharge, potentially preventable readmission and standardized Medicare payment per stay according to their therapy mix. The primary FY 2024 analysis uses one observation per facility. A [longitudinal follow-up](longitudinal.md) repeats the analysis in FY 2022 and examines changes in the same 748 facilities. We developed the question after reviewing the earlier dose analysis, so the findings are exploratory.

## Source files

Download the FY 2024 [Medicare utilization file by geography and provider](https://data.cms.gov/provider-summary-by-type-of-service/medicare-post-acute-care-hospice/medicare-post-acute-care-utilization-inpatient-rehabilitation-facility-by-geography-and-provider) and the **September 23, 2026** release from the [CMS inpatient rehabilitation archive](https://data.cms.gov/provider-data/archived-data/inpatient-rehabilitation-facilities). Extract the three facility files listed below. Rename the four CSVs in `data/raw/` without opening and resaving them in a spreadsheet. The row counts exclude headers.

| Local filename | CMS dataset | Rows | Use in Model A |
|---|---|---:|---|
| `pac_irf_by_provider.csv` | [FY 2024 IRF by Geography and Provider](https://data.cms.gov/provider-summary-by-type-of-service/medicare-post-acute-care-hospice/medicare-post-acute-care-utilization-inpatient-rehabilitation-facility-by-geography-and-provider/api-docs) | 1,218 | Therapy minutes, stays, standardized payment and patient characteristics |
| `irf_general_information.csv` | [General Information](https://data.cms.gov/provider-data/dataset/7t8x-u3ir) | 1,222 | Ownership and facility identifiers |
| `irf_provider_data.csv` | [Provider Data](https://data.cms.gov/provider-data/dataset/v9e4-nwhh) | 79,430 | Quality rates and measure volumes |
| `irf_conditions.csv` | [Conditions](https://data.cms.gov/provider-data/topics/inpatient-rehabilitation-facilities) | 10,998 | Nine impairment counts per facility and their footnotes |

The [FY 2024 version](https://data.cms.gov/provider-summary-by-type-of-service/medicare-post-acute-care-hospice/medicare-post-acute-care-utilization-inpatient-rehabilitation-facility-by-geography-and-provider/api-docs) has identifier `17c8fb2d-427c-4b65-8296-200ac9a9f4a3`. Its 1,165 provider records cover October 2023 through September 2024. We set aside 53 state and national rows. Standardized payment per stay is `TOT_MDCR_STDZD_PYMT_AMT` divided by `TOT_EPSD_STAY_CNT`, rounded to the nearest dollar and modeled in thousands of dollars.

The [CMS release notes](https://www.cms.gov/medicare/quality/inpatient-rehabilitation-facility/irf-quality-public-reporting) date the two quality measures to October 2023 through September 2025. We use `I_019_02_DTC_RS_RATE` for community discharge and `I_017_01_PPR_PD_RSRR` for readmission. These rates include a year beyond the utilization window. [Measure periods](../data/processed/irf_measure_periods.csv)

[The main workflow](../README.md#reproduce-the-analysis) checks all four files against the SHA-256 hashes in the [published count audit](../data/processed/mode_mix_post_audit/data_audit.json) before cleaning. If a hash differs, check the release date and use the original download. To check the files alone, run `python -m src._infra.input_provenance`.

The cleaning script reads identifiers as text to preserve leading zeros. It matches exact identifiers and builds a [crosswalk](../data/processed/ccn_crosswalk.csv) for lettered hospital unit identifiers. The main analysis reconstructs the therapy shares from reported minutes and the impairment shares from the original counts and footnotes. The historical fill rule in the cleaning audit applies to the earlier dose study.

The Conditions file and database must each contain all nine impairment categories. An individual facility with an incomplete profile remains eligible for Model B if it meets the other criteria. Model A combines the two spinal cord categories and uses “All other conditions” as the reference, leaving seven impairment shares in the regression.

## Therapy shares and comparisons

The [CMS utilization methodology](https://data.cms.gov/sites/default/files/2026-08/338c40d4-05f7-4339-9ef8-0a7834fcf538/MUP_PAC_RY26_Methodology.pdf#page=15) describes the first two weeks of care as the recording window for therapy minutes. For each facility, we summed minutes across physical therapy (PT), occupational therapy (OT) and speech-language pathology (SLP). This total is the denominator for all four shares. The public file combines group and concurrent minutes. Co-treatment, in which clinicians work together with one patient, has its own category.

| Share of recorded minutes | Median (25th to 75th percentile) | Higher share in the comparison | Corresponding lower share |
|---|---:|---:|---|
| Group or concurrent | 2.07% (0.04% to 13.84%) | 10 percentage points | Individual therapy |
| Co-treatment | 0.025% (0% to 0.49%) | 5 percentage points | Individual therapy |
| PT | 44.97% (42.73% to 46.90%) | 5 percentage points | OT |
| SLP | 9.92% (6.79% to 13.83%) | 5 percentage points | OT |

Mode and discipline describe the same minutes from two perspectives. We entered all four shares together. For example, comparing facilities with 2% and 12% group or concurrent therapy at the same co-treatment share implies a ten-point difference in the opposite direction for individual therapy. The model also holds the discipline shares fixed. Facilities may differ in total therapy time, and the data do not identify which patients received each mode.

The contrast sizes set the units of the regression coefficients. Co-treatment exceeded 5% at only 63 of 938 facilities. A five-point difference in that share is therefore large relative to typical practice. For group or concurrent therapy, 191 facilities reported zero minutes and 40 reported shares above 30%. The [spline analysis](group_share_nonlinearity.md) examines how the estimated association varies across the observed range.

## How the two quality measures differ

CMS reports two risk-standardized rates. [Successful community discharge](https://www.cms.gov/files/document/dtc-technicalspecificationreport-irf-pdf.pdf#page=5) requires discharge home, with or without home health services, followed by 31 days alive without an unplanned admission to an acute care or long-term care hospital. The [30-day post-discharge readmission measure](https://www.cms.gov/files/document/irf-qrp-claims-based-measures-specifications-manual.pdf#page=10) focuses on readmissions classified as potentially preventable.

A stay can fail to meet the community discharge definition for reasons other than readmission, including discharge to another facility. The measures also have different eligibility rules. In **916 of 938 facilities**, the reported numbers of eligible stays differed. Equal counts at the other 22 facilities do not establish that the same stays contributed to both rates. The two associations therefore cannot be combined into a net benefit or interpreted as a trade-off for individual patients.

## Sample and model comparisons

Of 1,165 facilities in the utilization file, 1,077 linked to Provider Data and 1,073 had a usable rate for each quality measure. Standardized payment was available directly from the utilization file. The [sample flow](../data/processed/mode_mix_post_audit/sample_flow.csv) starts with facilities that had the relevant outcome. The first impairment term accounts for the entire drop at that stage because a missing count prevents calculation of the full profile.

| Eligibility | Community discharge | Readmission | Payment |
|---|---:|---:|---:|
| Outcome available | 1,073 | 1,073 | 1,165 |
| Therapy shares and other covariates available (B) | 1,063 | 1,063 | 1,065 |
| Excluded for incomplete impairment profiles | 125 | 125 | 127 |
| Complete profiles (A and C) | 938 | 938 | 938 |

The same 938 facilities contributed to all three Model A regressions. Of the 125 excluded from each quality regression because of incomplete profiles, 95.2% were hospital-based units, compared with 60.0% of retained facilities. Median annual Medicare stays were 121 and 281.5, respectively. [Retained and excluded facilities](../data/processed/mode_mix_post_audit/retained_excluded_characteristics.csv) · [Balance after weighting](selection_weighted_regression.md#covariate-balance)

### What changes with sample restriction and adjustment?

We first compared Models B and C to isolate the change in sample. We then compared C and A to assess adjustment for the seven impairment shares on the same facilities. Each entry is the adjusted difference for a ten-percentage-point higher group or concurrent share. Rate differences are in percentage points and payment differences are in dollars per stay.

| Model | Eligible facilities | Impairment shares | Community discharge | Readmission | Payment |
|---|---|---|---:|---:|---:|
| B | All otherwise eligible | Omitted | +0.960 | +0.180 | −$127 |
| C | Model A sample | Omitted | +1.028 | +0.193 | −$112 |
| **A** | **Model A sample** | **Included** | **+0.904** | **+0.153** | **−$23** |

Both rate estimates increased slightly with sample restriction and decreased after adjustment for impairment shares. The payment estimate moved closer to zero after adjustment, and all three payment intervals included zero. These comparisons describe changes in the fitted coefficients. They cannot quantify how much selection bias or confounding remains. [All estimates and intervals](../data/processed/mode_mix_post_audit/all_36_estimates.csv)

### Estimation and uncertainty

We used ordinary least squares with equal facility weights and state fixed effects. All models included the four therapy shares, ownership, facility setting, mean age, mean HCC risk score, the percentages of beneficiaries with dual Medicare and Medicaid eligibility and with a rural mailing ZIP code, their suppression indicators and log Medicare stays. The [CMS data dictionary](https://data.cms.gov/data-api/v1/dataset/17c8fb2d-427c-4b65-8296-200ac9a9f4a3/dictionary) defines rural status using the Medicare mailing address. For either percentage marked with an asterisk, we divided five by the facility’s beneficiary count and converted the result to a percentage. [Table S5](manuscript_supplement.md#additional-checks-after-the-main-analysis) varies the two counts separately while keeping the impairment count rule fixed.

Pointwise 95% confidence intervals and two-sided tests use state-clustered CR1 standard errors and a t distribution with 50 degrees of freedom (51 groups). We applied the Benjamini–Hochberg procedure to the 12 Model A tests across four therapy shares and three outcomes. The confidence intervals are unadjusted for multiplicity. This explains why the co-treatment interval for readmission excludes zero while its adjusted q-value of 0.053 exceeds 0.05. The adjustment covers the primary family only. [Primary results](../data/processed/mode_mix_post_audit/primary_12.csv)

### Fit the discharge model in pandas and statsmodels

After `python run.py`, run this example from the project root. It uses the same facility data and predictors as [Model A](../src/main_analysis.py). The formula includes a separate intercept for each state. Clustering by state allows the errors within a state to be correlated.

```python
import pandas as pd
import statsmodels.formula.api as smf

from src._infra.results import checked_results
from src.cohort import ADJUST, EXPOSURES, imp_terms

data = pd.read_csv(checked_results() / "cohort_private.csv", dtype={"ccn": str})
data = data.rename(columns={"i_019_02_dtc_rs_rate": "discharge"})
predictors = EXPOSURES + ADJUST + imp_terms(data)
sample = data.dropna(subset=["discharge", "state"] + predictors)

formula = "discharge ~ " + " + ".join(predictors) + " + C(state)"
model = smf.ols(formula, data=sample)
result = model.fit(cov_type="cluster", cov_kwds={"groups": sample["state"]}, use_t=True)

print(len(sample))
print(result.params[EXPOSURES])
print(result.conf_int().loc["group10"])
```

The sample contains 938 facilities. The coefficient on `group10` is 0.904 percentage points (95% CI 0.513 to 1.295). The full analysis repeats the fit for readmission and payment and adjusts the 12 p-values together.

<details>
<summary>Reproduce the four share distributions and the case-count comparison</summary>

After [the main analysis](../README.md#reproduce-the-analysis), run this Python code from the repository root. The two volume columns come from the CMS Provider Data file.

```python
from src._infra.results import load_inputs

cohort, members, _ = load_inputs()
ids = members.loc[members.model == "A_complete_composition"].groupby("outcome").ccn.agg(set)
assert ids["DTC"] == ids["RSRR"] == ids["PAY"]
sample = cohort.loc[sorted(ids["DTC"])]
shares = sample[["group10", "cotreat5", "pt5", "slp5"]] * [10, 5, 5, 5]
print(shares.quantile([0.25, 0.50, 0.75]))
print((shares.cotreat5 > 5).sum(), (shares.group10 == 0).sum(), (shares.group10 > 30).sum())
volumes = sample[["i_019_02_dtc_volume", "i_017_01_ppr_pd_volume"]]
assert volumes.notna().all(axis=None)
print(volumes.iloc[:, 0].ne(volumes.iloc[:, 1]).sum(), len(sample))
```

</details>

## Decisions that shaped the current study

| Decision and timing | Reason | Consequence |
|---|---|---|
| Keep co-treatment and group/concurrent therapy separate in both studies | Co-treatment involves clinicians working with the same patient. Group and concurrent treatment describe how a clinician delivers therapy across patients. | The earlier dose model included separate mode covariates. Model A makes same-window therapy shares the exposures of interest. |
| Revisit the daily-dose question after the earlier results were available | First-two-week therapy minutes and full-stay covered days measure different windows. | The current exploratory question uses shares of recorded minutes. The historical ratio and estimates remain available. |
| Rebuild the impairment composition after auditing the CMS footnotes | CMS distinguishes a suppressed small count from unavailable information. | We use 5 as a working value for a suppressed count of 1–10. An unavailable or absent category leaves the full composition unknown. |
| Examine influence, selection, payment scale and curvature after seeing Model A | A subset of otherwise eligible facilities lacked calculable impairment shares, and high-payment facilities had larger residuals. | The follow-up analyses have separate reports. Primary estimates and their original adjustment for multiple testing are reported together. |

### Comparing settings

After reviewing Model A and the exact-identifier check, we examined whether a common group/concurrent slope adequately described both settings. We added one interaction per outcome and applied Holm adjustment to those three tests separately. The discharge result prompted further checks of volume, linkage and the observed range of therapy shares. All these comparisons are exploratory. [Setting analysis](setting_heterogeneity.md)

## How much does the small-count assumption matter?

Of the 938 facilities in Model A, 647 had at least one impairment count reported as `Less than 11`. The main analysis uses 5 as an approximation for these counts. This follow-up uses 1 and 10 to check the two ends of the reported range. Each fit keeps the original facilities and leaves unavailable counts missing. The table gives adjusted differences and 95% confidence intervals for a 10-percentage-point higher group or concurrent therapy share.

| Assumed count | Successful community discharge (pp) | Potentially preventable readmission (pp) | Medicare payment per stay |
|---|---:|---:|---:|
| 1 | +0.910 [0.524, 1.296] | +0.156 [0.090, 0.222] | −$28 [−$357, +$301] |
| 5 (primary) | +0.904 [0.513, 1.295] | +0.153 [0.087, 0.218] | −$23 [−$353, +$306] |
| 10 | +0.897 [0.503, 1.292] | +0.149 [0.083, 0.216] | −$24 [−$356, +$309] |

Both rate associations met the 5% Benjamini–Hochberg threshold under all three assumptions, and each payment interval included zero. For a five-point higher co-treatment share, the readmission estimate also moved little (+0.094, +0.092 and +0.092 pp), although its adjusted q-value crossed 0.05 (0.046, 0.053 and 0.060). Each adjustment covers the same 12 therapy comparisons within one scenario.

After the main analysis, run `python -m src.supplementary.small_count_sensitivity` to print all estimates, 95% intervals and adjusted q-values.
