"""Check how Model A changes with facility matching, volume and state composition."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from check_linkage import ccn, jaccard, norm
from irf_common import adjusted_pvalues, imp_terms, tidy
from mode_mix_io import followup, load_inputs, load_outcome_sample
from mode_mix_post_audit import ADJUST, EXPOSURES, OUTCOMES, construct, source_hashes
from strict_regression import fit

MODEL = "A_complete_composition"
VOLUMES = {"DTC": "i_019_02_dtc_volume", "RSRR": "i_017_01_ppr_pd_volume"}


def linkage_samples(sample, names):
    if not names.index.is_unique or not sample.ccn_source.is_unique:
        raise ValueError("Expected one-to-one facility links")
    exact = sample.ccn_source.eq(sample.index)
    general = names.loc[sample.ccn_source]
    similarity = pd.Series(
        [jaccard(a, b) for a, b in zip(general, norm(sample.prvdr_name))], index=sample.index
    )
    if similarity.loc[~exact].isna().any():
        raise ValueError("Missing name similarity for a crosswalk match")
    return {
        "exclude_zero_overlap_crosswalk": sample.loc[exact | similarity.gt(0)],
        "exact_ccn_only": sample.loc[exact],
    }


def state_jackknife(sample, y, terms, original):
    # Rebuild the fixed effects after each deletion, including for singleton states.
    deleted = {}
    for state in sorted(sample.state.unique()):
        remaining = sample.loc[sample.state.ne(state)]
        table, _, _ = fit(remaining, y, terms)
        deleted[state] = table.loc[EXPOSURES, "coef"]
    estimates = pd.DataFrame(deleted)
    groups = len(deleted)
    centered = estimates.sub(estimates.mean(axis=1), axis=0)
    se = np.sqrt((groups - 1) / groups * centered.pow(2).sum(axis=1))
    result = tidy(EXPOSURES, original.loc[EXPOSURES, "coef"].to_numpy(), se.to_numpy(), groups - 1)
    result = result.set_index("term")
    result["clusters"] = groups
    result["min_coef"] = estimates.min(axis=1)
    result["omitted_at_min"] = estimates.idxmin(axis=1)
    result["max_coef"] = estimates.max(axis=1)
    result["omitted_at_max"] = estimates.idxmax(axis=1)
    return result


def refits(sample, names, y, terms, outcome):
    for variant, subset in linkage_samples(sample, names).items():
        # The exact matches in this release are all freestanding facilities.
        adjust = [t for t in terms if t != "unit" or subset.unit.nunique() > 1]
        yield variant, subset, fit(subset, y, adjust)
    weights = {"stay_volume": "tot_epsd_stay_cnt"}
    if outcome in VOLUMES:
        weights["quality_measure_volume"] = VOLUMES[outcome]
    for variant, column in weights.items():
        yield variant, sample, fit(sample, y, terms, w=sample[column])


def build_results(dest, batch):
    _, members, primary = load_inputs(batch)
    # Reconstruct the cohort to recover volumes from the same CMS inputs as the outcomes.
    data, audit = construct()
    saved = json.loads((batch / "data_audit.json").read_text(encoding="utf-8"))
    if audit["source_sha256"] != saved.get("source_sha256"):
        raise ValueError("CMS files differ from the Model A inputs. Rerun step 12.")
    cohort = data.set_index("ccn")
    terms = EXPOSURES + ADJUST + imp_terms(cohort)
    general = pd.read_csv("data/raw/irf_general_information.csv", dtype=str, keep_default_na=False)
    names = norm(general["Provider Name"])
    names.index = ccn(general["CMS Certification Number (CCN)"])
    columns = ["coef", "se", "ci_low", "ci_high", "p"]
    comparisons, states = [], []
    for outcome, y in OUTCOMES.items():
        sample = load_outcome_sample(cohort, members, MODEL, outcome)
        eligible = cohort.dropna(subset=["state", y, *terms])
        if set(eligible.index) != set(sample.index):
            raise ValueError(f"Model A membership changed for {outcome}")
        original, _, groups = fit(sample, y, terms)
        ref = primary.loc[outcome]
        if (
            set(ref.index) != set(EXPOSURES)
            or not (ref.model.eq(MODEL) & ref.n.eq(len(sample)) & ref.clusters.eq(groups)).all()
            or not np.allclose(original.loc[ref.index, columns], ref[columns], atol=1e-6, rtol=0)
        ):
            raise ValueError(f"Could not reproduce Model A for {outcome}")
        states.append(state_jackknife(sample, y, terms, original).assign(outcome=outcome))
        for variant, subset, (table, _, clusters) in refits(sample, names, y, terms, outcome):
            comparisons.append(
                table.loc[EXPOSURES, columns].assign(
                    outcome=outcome, variant=variant, n=len(subset),
                    hospital_units=int(subset.unit.sum()), clusters=clusters,
                )
            )

    results = pd.concat(comparisons).reset_index()
    jackknife = pd.concat(states).reset_index()
    jackknife["q_bh_jackknife_12"] = adjusted_pvalues(jackknife.p, "fdr_bh")
    current = source_hashes(Path("."))
    if any(current[name] != digest for name, digest in audit["source_sha256"].items()):
        raise RuntimeError("CMS inputs changed during the sensitivity analysis.")
    first = ["outcome", "term", "variant", "n", "hospital_units", "clusters"]
    results[first + columns].to_csv(
        dest / "linkage_and_volume.csv", index=False, float_format="%.10g", lineterminator="\n"
    )
    state_columns = [
        "outcome", "term", "clusters", *columns, "q_bh_jackknife_12",
        "min_coef", "omitted_at_min", "max_coef", "omitted_at_max",
    ]
    jackknife[state_columns].to_csv(
        dest / "state_jackknife.csv", index=False, float_format="%.10g", lineterminator="\n"
    )


if __name__ == "__main__":
    files = ["linkage_and_volume.csv", "state_jackknife.csv"]
    with followup(__file__, files, extra=["src/check_linkage.py"]) as (dest, batch):
        build_results(dest, batch)
