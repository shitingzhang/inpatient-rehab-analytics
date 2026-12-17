# Therapy mix and outcomes in US inpatient rehabilitation

[Paper](docs/manuscript.md) · [Supplement](docs/manuscript_supplement.md) · [Power BI preview](dashboard/README.md) · [All 12 estimates](data/processed/mode_mix_post_audit/primary_12.csv) · [Reproduce](#reproduce-the-analysis)

**Across US inpatient rehabilitation facilities, how do therapy delivery and discipline mix relate to community discharge, readmission and Medicare payment?** Four public Medicare files covered 1,165 facilities. The main analysis included 938 with complete information.

## Three data decisions

- **Suppressed and missing values.** For dual eligibility and rural residence, CMS uses `*` for suppressed percentages and `+` for unavailable values. I approximated suppressed counts with five beneficiaries, kept a suppression indicator and left unavailable values missing. The Conditions file has its own footnote rules.
- **Facility identifiers.** Hospital units can have a letter in their certification number (CCN) and a digit in the utilization file. I kept leading zeros, mapped the identifiers and checked that each match was unique.
- **Time windows.** Therapy minutes cover the first two weeks, while length of stay covers the entire admission. I calculated shares using minutes from the same window. FY 2024 utilization and payment data were linked to quality measures covering FY 2024–2025.

[Data sources and study decisions](docs/study_design.md) · [Sensitivity to facility matching](docs/notes/model_a_robustness.md)

## Results

We compared facilities in the same state with a **10-percentage-point difference in group or concurrent therapy share**. The higher share corresponds to an equal reduction in individual therapy, holding co-treatment, discipline mix and other measured characteristics fixed. The [median group or concurrent share was 2.07%](docs/notes/group_share_nonlinearity.md#exposure-support).

| Outcome | Adjusted difference | 95% confidence interval |
|---|---:|---:|
| Successful community discharge | +0.90 percentage points | +0.51 to +1.30 |
| Potentially preventable readmission | +0.15 percentage points | +0.09 to +0.22 |
| Standardized Medicare payment per stay | −23 USD | −353 to +306 USD |

Only the discharge and readmission associations shown here met the 5% false discovery rate threshold across [12 tests](reports/figures/model_a_forest.png).

Successful community discharge requires returning home and surviving 31 days without an unplanned admission to an acute care or long-term care hospital. The readmission measure counts potentially preventable hospital readmissions within 30 days. At 916 of 938 facilities, the two rates covered different numbers of stays. These facility averages cannot establish a [trade-off for individual patients](docs/study_design.md#how-the-two-quality-measures-differ).

## Did the pattern hold over time?

![Adjusted estimates for the full cohorts and the 748 matched facilities. The final row compares changes within those facilities.](reports/figures/longitudinal.png)

In FY 2022 (825 facilities), the discharge difference was +1.12 points. The readmission estimate (+0.08 points) was smaller than in FY 2024 and did not meet the adjusted threshold.

Among the 748 matched facilities, the median absolute change in group or concurrent share was just **0.64 percentage points**. Only 21 changed by at least 10 points. A 10-point greater increase in share corresponded to a 0.72-point greater change in discharge and a 0.07-point greater change in readmission. Neither met the 5% threshold after adjustment for eight longitudinal comparisons.

[Annual and longitudinal results](docs/notes/longitudinal.md) · [Facility settings](docs/notes/setting_heterogeneity.md) · [Selection and weighting](docs/notes/selection_weighted_regression.md) · [Certification history](docs/notes/certification_sensitivity.md)

<a name="what-the-therapy-measures-capture"></a>
<a name="methodological-audit--pivot"></a>

These exploratory comparisons use facility averages. The [study design](docs/study_design.md#decisions-that-shaped-the-current-study) explains why the analysis changed after the initial results.

## Reproduce the analysis

For the **938-facility study**, download the [four CMS files](docs/study_design.md#source-files). Put them in [`data/raw/`](data/raw/) under the listed names without resaving them in a spreadsheet. Run both commands from the project root with Python 3.11+ (tested on 3.11 and 3.14).

```sh
python -m pip install -r requirements.txt
python run.py
```

[run.py](run.py) checks the downloads, [links facilities](src/clean_data.py), [builds the SQLite database](src/build_database.py) and fits the models. Compare `outputs/primary_12.csv` with the [12 reference estimates](data/processed/mode_mix_post_audit/primary_12.csv). The file `outputs/run_metadata.json` records the time, Python and package versions, and CMS file hashes.

Start with [one discharge regression in pandas and statsmodels](docs/study_design.md#fit-the-discharge-model-in-pandas-and-statsmodels). For the full study, [cohort.py](src/cohort.py) constructs the therapy shares and covariates, [main_analysis.py](src/main_analysis.py) selects the samples and compares models A, B and C, and [regression.py](src/regression.py) fits the models.

<details>
<summary>Optional longitudinal analysis and tests</summary>

For the **748-facility follow-up** and the figure above, add the [two historical downloads](docs/notes/period_check.md#reproduction) and run `python -m src.longitudinal`. The facility-level panel stays in the local `outputs/` folder.

After the main analysis, run `python -m unittest discover tests`. The tests use the four main files and generate the robustness, weighting and setting tables they need.

[All analyses and data requirements](data/processed/README.md#local-runs)

</details>

<a name="historical-analyses"></a>

[Results and analysis guide](data/processed/README.md) · [Earlier dose and screening work](docs/archive/historical_analyses.md)

## SQL and Power BI

Run `python -m sql.export_sql` to export the [seven descriptive SQL queries](sql/analytical_queries.sql) to `outputs/sql/`. The [Power BI report](dashboard/README.md) displays the adjusted estimates from Python.

![Power BI overview of therapy mix and outcomes for 938 facilities](reports/figures/dashboard_therapy_mix.png)

## Acknowledgments

I chose the therapy definitions and revised the handling of suppressed counts. I used AI tools for coding, analysis checks and editing, and reviewed the interpretation of the results.

Shiting Zhang
