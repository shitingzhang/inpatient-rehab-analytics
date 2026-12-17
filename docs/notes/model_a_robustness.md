# Does the group therapy finding depend on which facilities carry the most weight?

The association with successful community discharge held across all the checks below. The readmission estimate stayed positive, but its confidence interval included zero in the smaller sample of freestanding facilities. Medicare payment estimates varied in direction.

## Facility matching and volume

Each row compares facilities with a 10-percentage-point higher group or concurrent therapy share at the same co-treatment and discipline mix. The two rates are in percentage points and standardized payment is in dollars per stay. Brackets show pointwise 95% confidence intervals.

| Model A or refit | Facilities | Community discharge | Readmission | Payment |
|---|---:|---:|---:|---:|
| Equal facility weights | 938 | +0.904 [0.513, 1.295] | +0.153 [0.087, 0.218] | −23 [−353, 306] |
| Exclude inferred matches with no name overlap | 884 | +1.021 [0.637, 1.404] | +0.153 [0.085, 0.220] | −9 [−335, 317] |
| Exact identifiers only | 375 | +0.975 [0.541, 1.410] | +0.122 [−0.003, 0.246] | +72 [−113, 257] |
| Weight by FY 2024 Medicare stays | 938 | +1.070 [0.639, 1.502] | +0.172 [0.061, 0.282] | −100 [−276, 76] |
| Weight by each CMS quality measure’s volume | 938 | +1.068 [0.614, 1.522] | +0.177 [0.068, 0.287] | — |

**Matching.** The [linkage checks](../../data/processed/README.md#facility-matching-check) examined specific flagged links. Here, 54 of the 563 crosswalk matches had no shared name tokens after [normalization](../../src/supplementary/check_linkage.py). Excluding them tests sensitivity to a broader review rule. A hospital and its rehabilitation unit can have different names even when correctly linked.

All 375 direct identifier matches were freestanding and all 563 crosswalk matches were hospital-based. Restricting the analysis to direct matches therefore changes the population as well as the matching rule. The setting indicator drops out because it is constant, and 47 state groups remain. These data cannot separate linkage error from setting differences.

**Volume.** The stay-weighted fits give larger Medicare programs more influence. For the two quality outcomes, a second set of weights uses the CMS case count for the corresponding rate over October 2023 through September 2025. These counts range from 31 to 5,404 for discharge and 31 to 5,030 for readmission. Payment has no corresponding quality measure count. All fits retain facility-level outcomes and state fixed effects, with CR1 standard errors clustered by state. The separate [selection analysis](selection_weighted_regression.md) addresses which facilities had complete impairment data.

## Removing one state group at a time

Across 51 refits per outcome, removing any single state group left both rate estimates positive. The ranges below describe the spread of point estimates. The confidence intervals use a state jackknife.

| Outcome | Lowest estimate (group omitted) | Highest estimate (group omitted) | Full estimate [jackknife 95% CI] |
|---|---:|---:|---:|
| Community discharge (pp) | +0.826 (MA) | +0.983 (FL) | +0.904 [0.499, 1.309] |
| Readmission (pp) | +0.142 (CA) | +0.173 (TX) | +0.153 [0.085, 0.220] |
| Payment ($ per stay) | −107 (CA) | +100 (FL) | −23 [−389, 342] |

For each coefficient, the jackknife variance is the sum of squared deviations of the 51 deletion estimates from their mean, multiplied by 50/51. Intervals center on the full Model A coefficient and use 50 degrees of freedom. Applying Benjamini–Hochberg separately to the 12 jackknife tests gave q = 0.000257 for both group/concurrent rate associations. The co-treatment readmission q-value was 0.061, compared with 0.053 in Model A.

## Reproduction

These exploratory checks followed the primary analysis. Run `python -m src.model_a_robustness` after [the main analysis](../../README.md#reproduce-the-analysis). The [matching and volume table](../../data/processed/mode_mix_post_audit/linkage_and_volume.csv) reports unadjusted p-values for all four therapy terms. The [state table](../../data/processed/mode_mix_post_audit/state_jackknife.csv) gives deletion ranges and jackknife inference for all 12 estimates. Both CSVs store payment in thousands of dollars per stay, as in [Model A](../../data/processed/mode_mix_post_audit/primary_12.csv).
