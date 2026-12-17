# SQL outputs: current batches and legacy snapshots

The seven tables from the historical descriptive workflow are available in the [SQL snapshot archive](https://github.com/shitingzhang/rehab-analytics/tree/14a4021262c552773a5b2c9315c5bcbbaddac9fd/data/processed/sql_outputs). The SQL script writes each new run under `data/processed/sql_outputs/runs/`.

After `python run.py`, run the SQL queries from the project root.

```sh
python -m sql.export_sql
python -m sql.export_sql --show-current
python -m sql.export_sql --show-last-successful
```

The exporter runs [queries 01–07](../sql/analytical_queries.sql) against one read-only database snapshot. It uses the same [run checks](../data/processed/README.md#interrupted-runs) as Model A. Each successful directory contains seven CSVs and a manifest recording the input and output hashes.

`--show-current` requires the latest attempt to have succeeded. After an interruption, `--show-last-successful` can locate an earlier complete export for inspection. Read all seven files from the same directory.

## Metric definitions

These are historical descriptive queries, not the current 938-facility model results.
The existing CSV aliases are retained for compatibility and should be interpreted as follows:

| Query / column | Meaning |
|---|---|
| 01/04 `mean_pay_per_stay`; 03 `avg_pay_per_stay` | Unweighted mean of available **actual Medicare payment per stay** across facilities, in dollars. Each facility's value is rounded to whole dollars before aggregation. This is not standardized payment, pooled national payment per stay, provider cost or charges. |
| 06 `facilities_with_rsrr` | Facilities in the ownership group with a non-NULL RSRR point estimate. The benchmark is the unweighted mean of all available facility RSRRs in the joined database. |
| 06 `clearly_worse` | Count whose lower RSRR interval bound is above that sample mean. A legacy alias, not a CMS or clinical quality classification. |
| 06 `clearly_better` | Count whose upper RSRR interval bound is below that sample mean. A legacy alias, not a CMS or clinical quality classification. |
| 06 `pct_clearly_worse` | 100 times the above-mean interval count divided by `facilities_with_rsrr`, rounded to one decimal. |

Query 06 does not use the official national-comparison labels supplied under raw QRP
measure `I_017_01_PPR_PD_COMP_PERF`. It treats the estimated sample mean as fixed and
does not adjust for its uncertainty or multiple comparisons. A missing bound does
not satisfy its comparison; the SQL does not create a separate missing-interval category.
Do not call the remaining facilities equivalent to the benchmark or officially average.

The current regression instead uses **standardized** Medicare payment per stay,
scaled to $1,000 (`std_pay_k`). The columns have distinct source totals and are not
interchangeable. See the [measurement audit](../README.md#methodological-audit--pivot).

Other historical limitations remain: the recorded-minutes/covered-days ratio is not
accurate daily intensity; the state rank uses rounded means and a minimum total
facility count, not per-outcome effective sample sizes; the earlier review flag is
distinct from the later screening demonstration; neither is an operationally validated tool.
Clarifying these labels does not change those algorithms or resolve their limitations.


## State-summary denominators (Query 04)

`facilities` counts all facilities in the state/region; eligibility still means at
least five **total** facilities. `facilities_with_dtc` and `facilities_with_rsrr`
count non-NULL outcome values actually contributing to the corresponding means.
These are facility counts, not patient counts. They add transparency, not a new filter.

The historical `dtc_rank` is retained: it ranks the one-decimal displayed mean.
Rounding can create ties between distinct means. Those ranks have no uncertainty
adjustment and should not be read as evidence of state quality differences. Showing
more decimals or breaking ties would not establish such evidence. A low valid count
also limits the interpretation even when total-facility eligibility is met.

No state/region, threshold, original mean or original rank is changed by adding
the two count columns. Earlier batches retain their original CSV schema.
