# Therapy mix and outcomes in US inpatient rehabilitation

[Paper](docs/manuscript.md) · [Supplement](docs/manuscript_supplement.md) · [Power BI preview](dashboard/README.md) · [All 12 estimates](data/processed/mode_mix_post_audit/primary_12.csv) · [Reproduce](#reproduce-the-analysis)

**Facilities with a higher share of group or concurrent therapy had higher rates of successful community discharge in both study periods.** The evidence was weaker when we followed the same 748 facilities over time.

## Results

The main study linked four public Medicare files. Of 1,165 facilities, **938** had the data needed for all three Model A regressions. Therapy and payment data cover fiscal year (FY) 2024. The two quality rates cover FY 2024–2025.

We compared facilities in the same state with a **10-percentage-point difference in group or concurrent therapy share**. The higher share corresponds to an equal reduction in individual therapy, holding co-treatment, discipline mix and other measured characteristics fixed. The [median group or concurrent share was 2.07%](docs/group_share_nonlinearity.md#exposure-support).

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

[Annual and longitudinal results](docs/longitudinal.md) · [Facility settings](docs/setting_heterogeneity.md) · [Selection and weighting](docs/selection_weighted_regression.md) · [Certification history](docs/certification_sensitivity.md)

<a name="what-the-therapy-measures-capture"></a>
<a name="methodological-audit--pivot"></a>

## Why measure shares?

An audit found that the earlier dose measure divided therapy minutes recorded over two weeks by days across the full stay. I switched to shares with a common recording window and separated suppressed counts from unavailable data. These decisions followed the initial results, so the study is exploratory. [Study design and decision history](docs/study_design.md#decisions-that-shaped-the-current-study)

## Reproduce the analysis

For the **938-facility study**, download the [four CMS files](docs/study_design.md#source-files). Put them in [`data/raw/`](data/raw/) under the listed names without resaving them in a spreadsheet. Run both commands from the project root with Python 3.14.

```sh
python -m pip install -r requirements.txt
python run.py
```

[run.py](run.py) checks the downloads, [links facilities](src/clean_data.py), [builds the SQLite database](src/build_database.py) and fits the models. The last line gives the folder containing your `primary_12.csv`. Compare its 12 rows with the [reference estimates](data/processed/mode_mix_post_audit/primary_12.csv). To find the folder later, run `python -m src.main_analysis --show-current`.

Start with [one discharge regression in pandas and statsmodels](docs/study_design.md#fit-the-discharge-model-in-pandas-and-statsmodels). For the full study, [cohort.py](src/cohort.py) constructs the therapy shares and covariates, [main_analysis.py](src/main_analysis.py) selects the samples and compares models A, B and C, and [regression.py](src/regression.py) fits the models.

<details>
<summary>Optional longitudinal analysis and tests</summary>

For the **748-facility follow-up** and the figure above, add the [two historical downloads](docs/period_check.md#reproduction) and run `python -m src.longitudinal`. The facility-level panel stays in the local run directory.

The tests need only the four main files. After `python run.py`, run these commands in order.

```sh
python -m src.model_a_diagnostics
python -m src.model_a_robustness
python -m src.supplementary.selection_weighted_regression
python -m src.setting_heterogeneity
python -m unittest discover -s tests
```

[All analyses, data requirements and interrupted runs](data/processed/README.md#local-runs)

</details>

<a name="historical-analyses"></a>

[Results and analysis guide](data/processed/README.md) · [Earlier dose and screening work](docs/historical_analyses.md)

## Acknowledgments

I led the study and drew on my rehabilitation experience to distinguish co-treatment from group and concurrent therapy. I used AI tools to help implement and check analyses and draft documentation, and I reviewed the results and their interpretation.

Shiting Zhang
