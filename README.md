# Therapy mix and outcomes in US inpatient rehabilitation

[Paper](docs/manuscript.md) · [Power BI](dashboard/README.md) · [Study design](docs/study_design.md) · [Supplement](docs/manuscript_supplement.md) · [Reproduce](#reproduce-the-analysis)

**How does therapy mix relate to a successful return home?**

Across **938 US facilities**, a 10-percentage-point higher share of group or concurrent therapy was associated with a **0.90-point higher community discharge rate**. The pattern recurred in an earlier period. Whether changing therapy mix within a facility improves outcomes remains uncertain.

## Results

[![Power BI summary of FY 2024 Model A. Per 10 percentage points more group or concurrent therapy, community discharge was 0.90 points higher, readmission 0.15 points higher and Medicare payment $23 lower per stay.](reports/figures/dashboard_therapy_mix.png)](dashboard/README.md)

In Model A, a higher group or concurrent share corresponds to an equal drop in the individual share. We adjusted for co-treatment, discipline mix, state, facility characteristics and patient mix. Of [12 comparisons](docs/manuscript.md#adjusted-associations), only the two rate differences highlighted above met the 5% false discovery rate threshold.

**How much did therapy mix explain?** Adding four therapy shares raised discharge R² from 29.00% to 30.92%. [Delivery mode contributed more than discipline mix](docs/manuscript_supplement.md#how-much-did-therapy-mix-explain), particularly in freestanding hospitals.

**Why can both rates be higher?** Successful discharge and potentially preventable readmission counted different numbers of eligible stays at [916 of 938 facilities](docs/study_design.md#how-the-two-quality-measures-differ). We cannot track individual patients after discharge.

### What held up over time?

| Sample | Discharge | Readmission |
|---|---:|---:|
| FY 2024 (938) | +0.90 pp | +0.15 pp |
| FY 2022 (825) | +1.12 pp | +0.08 pp |
| Changes (748) | +0.72 pp | +0.07 pp |

*Percentage points (pp) per 10 pp of group or concurrent therapy. The last row compares changes at the same facilities.* [Intervals and adjusted p values](docs/notes/longitudinal.md)

Only discharge met the adjusted threshold in FY 2022. Within facilities, the median absolute change in group or concurrent share was 0.64 points. Just 21 of 748 changed by at least 10 points. None of the eight tests of change met the adjusted threshold.

[Compare periods visually](docs/manuscript.md#changes-within-facilities) · [Check therapy minutes, observed rates and timing](docs/manuscript_supplement.md#therapy-minutes-observed-rates-and-timing)

<a name="what-the-therapy-measures-capture"></a>
<a name="methodological-audit--pivot"></a>

## Working with Medicare data

Of 1,165 facilities in the Medicare utilization file, 938 had complete Model A data.

- **Time windows.** I [replaced a daily dose measure](docs/study_design.md#decisions-that-shaped-the-current-study) that mixed two weeks of therapy with full stays. All shares use the first two weeks. FY 2024 utilization is linked to FY 2024–2025 quality rates.
- **Identifiers.** I preserved leading zeros and [matched hospital units](src/clean_data.py) whose certification numbers contained a letter where the utilization file used a digit.
- **Suppression.** For dual eligibility and rural residence, I flagged suppressed percentages (`*`), approximated their counts with five beneficiaries and kept unavailable values (`+`) missing.

## Reproduce the analysis

Save the [four CMS files](docs/study_design.md#source-files) in [`data/raw/`](data/raw/) under the listed names without resaving them. From the project root, use Python 3.11+ (tested on 3.11 and 3.14).

```sh
python -m pip install -r requirements.txt
python run.py
python -m unittest discover tests
```

[run.py](run.py) verifies the files, builds the [SQLite database](src/build_database.py) and fits [Model A](src/main_analysis.py). Compare `outputs/primary_12.csv` with the [reference estimates](data/processed/mode_mix_post_audit/primary_12.csv). File hashes and software versions are in `outputs/run_metadata.json`.

<details>
<summary>Python walkthrough, SQL queries and follow-up analyses</summary>

- [Fit one discharge model in pandas and statsmodels](docs/study_design.md#fit-the-discharge-model-in-pandas-and-statsmodels) · [Therapy shares](src/cohort.py) · [Regression code](src/regression.py)
- Export [seven descriptive SQL queries](sql/analytical_queries.sql) with `python -m sql.export_sql`. The [Power BI pages](dashboard/README.md) use the Python estimates.
- For [changes within facilities](docs/manuscript.md#changes-within-facilities), add the [two historical downloads](docs/notes/period_check.md#reproduction) and run `python -m src.longitudinal`.
- [All results, commands and extra downloads](data/processed/README.md#local-runs)

</details>

<a name="historical-analyses"></a>

[Earlier dose and screening analyses](docs/archive/historical_analyses.md)

**Shiting Zhang** · I chose the therapy definitions, revised the handling of suppressed counts and reviewed the interpretation. I used AI tools for coding, analysis checks and editing.
