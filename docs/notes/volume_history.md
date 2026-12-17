# Why did Medicare stay counts change so much at 30 facilities?

Among 748 matched facilities, 28 reported more than twice as many Medicare stays in FY 2024 as in FY 2022 and two reported less than half. **A short first reporting year is a plausible explanation for much of the growth.** The records cannot distinguish months of operation from changes in capacity, referrals or Medicare participation.

![Annual medians for stays, HCC risk and group or concurrent therapy share in the three groups](../../reports/figures/volume_history.png)

## Did the facilities see more patients?

All 28 facilities with growth served more distinct Medicare beneficiaries. By FY 2024 their stay counts were 3.89 times the FY 2022 level. They served **3.73 times as many people**, with **1.04 times as many stays per person**. At the two facilities with declines, the corresponding factors were 0.47, 0.48 and 0.98. Changes in the number of people served accounted for most of the change in both directions.

For each facility, stays equal distinct beneficiaries multiplied by stays per beneficiary. We used the geometric mean of each facility’s FY 2024 to FY 2022 ratio so the factors multiply before rounding. Each facility carries equal weight. These are Medicare counts within facilities.

## When did the change occur?

The September 2024 CMS directory dated certification to FY 2022 (October 2021 through September 2022) at 22 of the 30 facilities. All 22 were in the growth group. None appeared under the same utilization ID in FY 2021. At 21 of the 22, stays had already more than doubled by FY 2023. All 22 had a larger absolute change in the first year than in the second.

| Group | Facilities | FY 2021 records | Median stays 2022 | 2023 | 2024 |
|---|---:|---:|---:|---:|---:|
| FY 2022 certification in the archive | 22 | 0 | 132.5 | 459 | 575 |
| Earlier certification in both directories | 8 | 8 | 114 | 149.5 | 186.5 |
| Other matched facilities | 718 | 713 | 298 | 310.5 | 327 |

The newer directory agreed on 19 of the 22 dates. It listed 2025 dates for the other three, even though these facilities had utilization records in 2022. We retained the historical dates as a distinct check. Among the 19 with consistent dates, median stays rose from 140 to 500 to 584. All 19 grew in both intervals. Directory dates may differ from first admissions. A missing provider row does not establish zero activity.

To check whether later certification went with a smaller first year, we included **all 33** matched facilities with FY 2022 dates in the archive, regardless of subsequent growth. For the 14 certified from October through March, FY 2022 stays were a median 51.6% of FY 2023 stays. For the 19 certified from April through September, the median was 25.5%. Among the 25 with agreeing dates the corresponding ratios were 48.9% and 21.4%. Eight of the 33 had an FY 2021 record, so a certification date alone cannot establish when a facility opened.

Public announcements confirm 2022 openings at [Tampa General](https://www.tgh.org/news/tgh-press-releases/2022/tampa-general-hospital-and-kindred-rehabilitation-services-open-new-rehabilitation-hospital) and [Quad Cities](https://investor.encompasshealth.com/news/news-details/2022/Quad-Cities-Rehabilitation-Institute-a-40-bed-inpatient-rehabilitation-hospital-now-open-in-Moline-Illinois/default.aspx). For the three discordant dates, contemporaneous sources reported [a new center at Capital](https://news.wfsu.org/wfsu-local-news/2022-04-20/hca-florida-capital-hospital-opens-new-rehabilitation-center), [a new unit at Woodmont](https://www.youtube.com/watch?v=YEFp9VsWtKc) and [plans at Southside](https://www.jaxdailyrecord.com/news/2022/jun/10/inpatient-rehab-unit-set-for-ascension-st-vincents/). We did not infer exact months of exposure or annualize counts.

Of the eight earlier providers, six grew and two declined. Two of the six had a dip in FY 2022 relative to both adjacent years. [OhioHealth and Select Medical](https://www.selectmedical.com/media-center/news-and-articles/news/select-medical-and-ohiohealth-expand-joint-venture-partnership/) announced an acquisition agreement in 2023, but the files cannot tie additional beds to the same billing ID. Both declines were in hospital units. Their median stays fell from 114 to 66 to 54. The reasons remain unresolved.

## Did patients and therapy change together?

The table gives the median of facility-level changes from FY 2022 to FY 2024. Shares are expressed in percentage points. The last column counts facilities where both the mean HCC risk score and the group or concurrent share rose.

| Group | Risk score | Group or concurrent share | Both rose |
|---|---:|---:|---:|
| All 30 | +0.475 | +2.25 | 23/30 |
| FY 2022 certification in the archive | +0.540 | +4.63 | 22/22 |
| Same FY 2022 date in both directories | +0.580 | +5.93 | 19/19 |
| Earlier certification | −0.015 | +0.02 | 1/8 |
| Other matched facilities | +0.030 | +0.01 | 201/718 |
| Freestanding subset of the other facilities | +0.030 | +0.88 | 96/290 |

Rows overlap. Among the 22, the median facility risk score was 2.075, 2.565 and 2.590 in successive years. The corresponding therapy shares were 3.06%, 8.29% and 10.86%. Differences of yearly medians need not equal median paired changes. Among all 33 with an archived FY 2022 date, 26 saw both measures rise, compared with 192 of the 686 with consistently earlier dates. Eighteen of the 22 with large changes were freestanding. The separate freestanding comparison helps put the broader comparison in context.

Across the 30, mean patient age increased by a median of one year, the same as in the other 718. Median changes were +1.00 pp for nontraumatic brain conditions, +0.81 pp for traumatic brain injury and +0.10 pp for stroke. The physical therapy share rose by 1.11 pp and speech-language therapy fell by 0.99 pp. The median change in facility mean length of stay was +0.075 days. The Conditions files lack row-specific dates. Risk scores can reflect coding and patient selection. Facility averages cannot show whether higher-risk patients received more group therapy.

## Does the ranking persist among established providers?

We applied each restriction to **all 748 pairs**, independently of the size of the subsequent change. The [fit gap](period_check.md#why-did-the-ranking-reverse) is positive when the volume interaction removes more residual variation than the setting interaction.

| Sample | Pairs | FY 2022 gap (pp) | FY 2024 gap (pp) |
|---|---:|---:|---:|
| All | 748 | −0.234 | +0.429 |
| Exclude consistent FY 2022 certifications | 723 | +0.156 | +0.490 |
| Exclude archived FY 2022 certifications | 715 | +0.223 | +0.617 |
| Earlier certification confirmed in both directories | 686 | +0.147 | +0.549 |
| Also observed in FY 2021 | 721 | +0.188 | +0.550 |

Each restriction removed the reversal. The ranking is sensitive to including providers early in their observed history. All checks were exploratory and change the population. We retain the original comparison and its uncertainty. The [separate check of both primary rate associations](certification_sensitivity.md) starts from all 938 facilities. Both associations persisted after excluding recent certifications.

## Reproduction

Follow the [period analysis instructions](period_check.md#reproduction). Save the CMS provider files for [FY 2021](https://data.cms.gov/sites/default/files/2025-08/d421bf20-d4e1-4648-a384-b2603d66f85d/RY_2025_RY_25_PAC_PUF_IRF_2021_main_final_unformatted.csv) as `data/raw/pac21.csv` and [FY 2023](https://data.cms.gov/sites/default/files/2025-08/5fc9b0e0-f756-4b7d-b896-29e91c152cfb/RY_2025_RY_25_PAC_PUF_IRF_2023_main_final_unformatted.csv) as `data/raw/pac23.csv`. Run `python -m src.supplementary.volume_history`. The [script](../../src/supplementary/volume_history.py) checks the downloads, matches annual records by utilization ID and state, and uses original certification numbers for directory dates. All 748 matched in FY 2023. The FY 2021 restriction uses presence alone. A missing FY 2021 record is never assigned zero stays. Each facility has equal weight.

[Annual counts and dates](../../data/processed/mode_mix_post_audit/volume_history.csv) · [Patient and therapy changes](../../data/processed/mode_mix_post_audit/volume_mix.csv) · [Certification timing](../../data/processed/mode_mix_post_audit/volume_timing.csv) · [Baseline checks](../../data/processed/mode_mix_post_audit/volume_baseline.csv)

In the change table, group10, cotreat5, pt5, slp5 and impairment shares are converted to percentage units. The two declining facilities are summarized as a separate group only in the annual counts table. The 30 were selected by an observed change in Medicare stays, so these comparisons describe a selected sample.
