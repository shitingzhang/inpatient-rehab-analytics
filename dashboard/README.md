# Therapy mix and outcomes in Power BI

[Study overview](../README.md) · [Paper](../docs/manuscript.md#adjusted-associations) · [View the estimates](data/primary_12.csv)

These two images were exported from Power BI Desktop. The first page summarizes the FY 2024 comparisons across 938 facilities. The top row shows the adjusted differences for a 10-percentage-point higher share of group or concurrent therapy.

![Therapy mix overview with adjusted differences for discharge, readmission and payment](../reports/figures/dashboard_therapy_mix.png)

<details>
<summary>View all 12 estimates, 95% confidence intervals and adjusted p values</summary>

![Power BI detail page for four therapy shares and three outcomes](../reports/figures/dashboard_therapy_details.png)

</details>

## Use the results in Power BI

Import [`primary_12.csv`](data/primary_12.csv) using **Get data → Text/CSV**.

| File | Contents |
|---|---|
| [`primary_12.csv`](data/primary_12.csv) | Twelve Model A estimates and intervals. Quality outcomes use percentage points. Standardized payment uses thousands of dollars per stay. |

<details>
<summary>Historical reference tables</summary>


| File | Contents |
|---|---|
| [`national_kpis.csv`](data/national_kpis.csv) | National summary of the historical facility cohort |
| [`state_summary.csv`](data/state_summary.csv) | State summaries. Measures are blank when fewer than three facilities contribute. |
| [`dose_effects.csv`](data/dose_effects.csv) | v1.2 and v1.3 dose estimates and the v1.3 discharge function supplement |
| [`dose_ladder.csv`](data/dose_ladder.csv) | Historical dose estimates across adjustment sets |
| [`sensitivity.csv`](data/sensitivity.csv) | Historical sensitivity estimates |
| [`exploratory_terms.csv`](data/exploratory_terms.csv) | Historical exploratory coefficients and version comparisons |
| [`outcomes.csv`](data/outcomes.csv) | Labels for the historical outcomes |

The exports label the revised dose results as `v1.3 historical dose model`. The historical dose coefficients compare facilities on the recorded-minutes-per-covered-day ratio. The current estimates compare therapy shares from the same recording window. Interpret the two sets of coefficients in their own units and sample definitions.

</details>

## Refresh the Model A table

After the [main analysis](../README.md#reproduce-the-analysis), run `python -m src.main_analysis --show-current` from the project root. In Power BI, point the query for `primary_12.csv` to the file in the folder the command prints. Refresh the report and check the summary text against the new estimates.

The [published table](data/primary_12.csv) and the seven historical exports stay unchanged. The [archived workflow](../docs/historical_analyses.md#reproducing-earlier-analyses) describes how to rebuild the historical tables.
