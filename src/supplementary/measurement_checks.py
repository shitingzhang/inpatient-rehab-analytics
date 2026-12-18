"""Check the role of total minutes, outcome standardization and the therapy window."""
from pathlib import Path

import pandas as pd

from src.cohort import (
    ADJUST, EXPOSURES, OUTCOMES, clean_minutes, imp_terms, load_inputs,
    shared_model_a, shares_from_minutes, total_minutes,
)
from src.longitudinal import RATES, earlier_sample, slopes
from src.regression import adjusted_pvalues
from src.supplementary.period_check import PAC, earlier_cohort
from src.supplementary.volume_history import MID
from src.utils import OUTPUT, check_inputs, digest

CURRENT = Path("data/raw/pac_irf_by_provider.csv")
OBSERVED = {"DTC": "i_019_02_dtc_obs_rate", "RSRR": "i_017_01_ppr_pd_obs_rate"}


def provider_minutes(path, sample):
    raw = pd.read_csv(path, dtype=str)
    providers = raw.loc[raw.SMRY_CTGRY.eq("PROVIDER")].set_index("PRVDR_ID")
    if not providers.index.is_unique or not providers.loc[sample.index, "STATE"].eq(sample.state).all():
        raise ValueError(f"Check provider identifiers and states in {path}")
    return clean_minutes(raw).loc[sample.index].astype(float)


def compare(sample, terms, minutes, next_year=None):
    """Change one measurement at a time, keeping the same facilities."""
    amount = total_minutes(minutes) / sample.tot_epsd_stay_cnt
    with_amount = sample.copy()
    with_amount["minutes_per_stay"] = amount
    adjusted = slopes(with_amount, terms + ["minutes_per_stay"], OUTCOMES)
    rows = [
        slopes(sample, terms, OUTCOMES).assign(specification="model_a"),
        adjusted.assign(specification="minutes_per_stay"),
        slopes(sample, terms, OBSERVED).assign(specification="observed_rates"),
    ]
    if next_year is not None:
        pooled = sample.copy()
        pooled[EXPOSURES] = shares_from_minutes(minutes + next_year)
        rows.append(slopes(pooled, terms, RATES).assign(specification="two_year_shares"))
    return pd.concat(rows, ignore_index=True)


def build_results():
    check_inputs()
    if digest(MID) != "0524e65fab86026b1eac2110f7f5d9be2b8d82ae9c86c24a0217222d1185e421":
        raise ValueError("Check the FY 2023 utilization file")
    cohort, members, _ = load_inputs()
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    late = shared_model_a(cohort, members, terms)
    early = earlier_sample(earlier_cohort(), terms)
    recent = compare(late, terms, provider_minutes(CURRENT, late))
    earlier = compare(early, terms, provider_minutes(PAC, early), provider_minutes(MID, early))
    results = pd.concat([recent.assign(fy=2024), earlier.assign(fy=2022)], ignore_index=True)

    # Keep each original 12-test family intact. Adjust all new checks together.
    results["family"] = ("model_a_" + results.fy.astype(str)).where(
        results.specification.eq("model_a"), "measurement_checks"
    )
    results["q_bh"] = results.groupby("family").p.transform(adjusted_pvalues, method="fdr_bh")
    return results[["fy", "specification", "outcome", "term", "n", "clusters",
                    "coef", "se", "ci_low", "ci_high", "p", "family", "q_bh"]]


if __name__ == "__main__":
    build_results().to_csv(OUTPUT / "measurement_checks.csv", index=False, float_format="%.10g")
