# Therapy mix and outcomes in US inpatient rehabilitation

[Paper](docs/manuscript.md) · [Power BI](dashboard/README.md) · [Study design](docs/study_design.md) · [Supplement](docs/manuscript_supplement.md) · [Reproduce](#reproduce-the-analysis)

This project looks at a practical question using public Medicare data: in US inpatient rehabilitation facilities (IRFs), how does the mix of group, concurrent, and individual therapy relate to whether patients return home successfully?

Across **938 US facilities** with complete data, a 10-percentage-point higher share of group or concurrent therapy was associated with a **0.90-percentage-point higher community discharge rate** and a **0.15-percentage-point higher potentially preventable readmission rate**. Standardized Medicare payment per stay was $23 lower, though that difference was not statistically meaningful.

## Main findings

[[reports/figures/dashboard_therapy_mix.png]](dashboard/README.md)

In Model A, raising the group or concurrent share means an equal drop in individual therapy. I adjusted for co-treatment, discipline mix, state, facility characteristics, and patient mix. Out of [12 primary comparisons](docs/manuscript.md#adjusted-associations), only the discharge and readmission differences above passed the 5% false discovery rate (FDR) threshold.

Adding the four therapy shares moved the discharge model's R² from 29.00% to 30.92%, with [delivery mode accounting for more of that lift than discipline mix](docs/manuscript_supplement.md#how-much-did-therapy-mix-explain)—especially in freestanding hospitals.

One counterintuitive result is that discharge and readmission both moved slightly upward. That can happen here because the two quality measures count different sets of eligible stays at [916 of the 938 facilities](docs/study_design.md#how-the-two-quality-measures-differ), and facility-level Medicare files do not let me follow individual patients after discharge.

### Does the pattern hold across years?

| Sample | Discharge | Readmission |
|---|---:|---:|
| FY 2024 (938) | +0.90 pp | +0.15 pp |
| FY 2022 (825) | +1.12 pp | +0.08 pp |
| Within-facility changes (748) | +0.72 pp | +0.07 pp |

*Percentage points (pp) per 10 pp higher group or concurrent therapy. Full intervals and adjusted p values are in [docs/notes/longitudinal.md](docs/notes/longitudinal.md).*

In FY 2022, only the discharge association passed the adjusted threshold. Looking at changes *within* the same facilities is harder: the median absolute shift in group or concurrent share was just 0.64 percentage points, and only 21 of 748 facilities moved by 10 points or more. None of the eight change tests passed the FDR threshold, so whether shifting therapy mix inside a facility actually improves outcomes remains open.

See also: [visual period comparison](docs/manuscript.md#changes-within-facilities) · [therapy minutes, observed rates and timing checks](docs/manuscript_supplement.md#therapy-minutes-observed-rates-and-timing)

<a name="what-the-therapy-measures-capture"></a>
<a name="methodological-audit--pivot"></a>

## Notes on the Medicare data

Starting from 1,165 facilities in the Medicare utilization file, 938 had complete data for Model A. Most of the work went into fixing three data issues:

- **Time windows:** My first draft used a daily therapy dose metric that divided two weeks of therapy minutes by full-stay days. I [replaced it](docs/study_design.md#decisions-that-shaped-the-current-study) so that every share uses the same two-week window, and linked FY 2024 utilization to FY 2024–2025 quality rates.
- **Facility IDs:** I kept leading zeros in certification numbers and [wrote a crosswalk](src/clean_data.py) to match hospital-based units whose IDs use a letter where the utilization file uses a digit.
- **Suppressed counts:** For dual eligibility and rural residence, I flagged suppressed percentages (`*`), approximated them using five beneficiaries, and left unavailable values (`+`) as missing.

## Reproduce the analysis

Download the [four CMS files](docs/study_design.md#source-files) into [`data/raw/`](data/raw/) keeping their original filenames and contents. From the project root with Python 3.11+ (tested on 3.11 and 3.14):

```sh
python -m pip install -r requirements.txt
python run.py
python -m unittest discover tests
```

[run.py](run.py) checks the input files, builds the [SQLite database](src/build_database.py), and fits [Model A](src/main_analysis.py). You can compare `outputs/primary_12.csv` against the [reference estimates](data/processed/mode_mix_post_audit/primary_12.csv); file hashes and package versions are saved in `outputs/run_metadata.json`.

<details>
<summary>Walkthrough, SQL queries, and follow-up scripts</summary>

- [Single-model walkthrough in pandas and statsmodels](docs/study_design.md#fit-the-discharge-model-in-pandas-and-statsmodels) · [Therapy shares](src/cohort.py) · [Regression code](src/regression.py)
- Export [seven descriptive SQL queries](sql/analytical_queries.sql) with `python -m sql.export_sql`. The [Power BI pages](dashboard/README.md) display the adjusted estimates produced in Python.
- To rerun [within-facility changes](docs/manuscript.md#changes-within-facilities), add the [two historical downloads](docs/notes/period_check.md#reproduction) and run `python -m src.longitudinal`.
- [Full index of outputs, commands, and extra downloads](data/processed/README.md#local-runs)

</details>

<a name="historical-analyses"></a>

[Archived dose and screening analyses](docs/archive/historical_analyses.md)

**Shiting Zhang** · I chose the therapy definitions, reworked how suppressed counts were handled, and reviewed the analysis and interpretation. I used AI tools to help with coding, checks, and editing.
