"""Keep each follow-up tied to a single completed run of the main analysis."""

from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from src._infra.model_publication import current_result_dir, publish_batch, require_matching_inputs
from src.cohort import MODEL_A, OUTCOMES

RESULTS_DIR = Path("data/processed/mode_mix_post_audit")
FOLLOWUPS = RESULTS_DIR / "followups"


def checked_results(root=RESULTS_DIR):
    """Check the main analysis first, then any requested follow-up against that run."""
    for directory in dict.fromkeys([RESULTS_DIR, root]):
        if not (directory / "run_status.json").exists():
            raise RuntimeError(f"No local run in {directory}. Run python run.py and any required follow-ups.")
        batch = current_result_dir(directory)
        require_matching_inputs(batch)
    return batch


@contextmanager
def followup(script, files, *, extra=(), root=None):
    script = Path(script).resolve().relative_to(Path.cwd().resolve())
    root = root or FOLLOWUPS / script.stem
    inputs = [RESULTS_DIR / "run_status.json", script, *extra]
    with publish_batch(root, files, inputs) as dest:
        primary = checked_results()
        yield dest, primary
        if checked_results() != primary:
            raise RuntimeError("The main results changed. Rerun this follow-up.")
    print("Results saved to", checked_results(root))


def load_inputs(results_dir=None):
    results_dir = results_dir or checked_results()
    cohort = pd.read_csv(results_dir / "cohort_private.csv", dtype={"ccn": str}, index_col="ccn")
    members = pd.read_csv(results_dir / "model_membership_private.csv", dtype={"ccn": str})
    primary = pd.read_csv(results_dir / "primary_12.csv", index_col=["outcome", "term"])
    if cohort.index.hasnans or not cohort.index.is_unique:
        raise ValueError("Each cohort row needs a unique facility identifier")
    if not primary.index.is_unique:
        raise ValueError("Duplicate outcome and term in the primary estimates")
    return cohort, members, primary


def load_outcome_sample(cohort, members, model, outcome):
    ids = members.loc[(members.model == model) & (members.outcome == outcome), "ccn"]
    if ids.empty or not ids.is_unique or not ids.isin(cohort.index).all():
        raise ValueError(f"Invalid facility membership for {model}, {outcome}")
    return cohort.loc[ids]


def model_a_sample(cohort, members, outcome, terms):
    """Require exactly the original complete cases before comparing another fit."""
    sample = load_outcome_sample(cohort, members, MODEL_A, outcome)
    eligible = cohort.dropna(subset=[OUTCOMES[outcome], "state", *terms])
    if set(sample.index) != set(eligible.index):
        raise ValueError(f"Model A membership changed for {outcome}")
    return sample


def shared_model_a(cohort, members, terms):
    """Use one sample only if all three outcomes have the same complete cases."""
    discharge = model_a_sample(cohort, members, "DTC", terms)
    for outcome in ("RSRR", "PAY"):
        sample = model_a_sample(cohort, members, outcome, terms)
        if set(sample.index) != set(discharge.index):
            raise ValueError(f"Model A membership differs for {outcome} and discharge")
    return discharge
