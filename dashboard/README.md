# Therapy mix and outcomes in Power BI

[Study overview](../README.md) · [Paper](../docs/manuscript.md#adjusted-associations) · [Download the 12 estimates](data/primary_12.csv)

These two Power BI Desktop exports summarize Model A for 938 facilities in FY 2024. The top row compares facilities with a 10-percentage-point difference in group or concurrent therapy share.

[![Adjusted differences for discharge, readmission and payment](../reports/figures/dashboard_therapy_mix.png)](../reports/figures/dashboard_therapy_mix.png)

## Reading the estimates

Each bar shows an adjusted difference. The lines show pointwise 95% confidence intervals. Only the group or concurrent therapy comparisons for discharge and readmission met the 5% false discovery rate threshold. The payment chart uses thousands of dollars per stay.

[![All 12 estimates with confidence intervals and adjusted p values](../reports/figures/dashboard_therapy_details.png)](../reports/figures/dashboard_therapy_details.png)

## Use the data in Power BI

Import [`primary_12.csv`](data/primary_12.csv) via **Get data → Text/CSV**. To use a [local run](../README.md#reproduce-the-analysis), select `outputs/primary_12.csv`. Each row contains one therapy share and one outcome. Multiply the payment estimate and interval bounds by 1,000 to display dollars. Quality rates already use percentage points.

[Earlier dose and screening tables](../docs/archive/historical_analyses.md#reproducing-earlier-analyses)
