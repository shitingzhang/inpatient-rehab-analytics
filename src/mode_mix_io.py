"""Keep each follow-up tied to one complete step 12 run."""

from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from _infra.model_publication import current_result_dir, publish_batch, require_matching_inputs

RESULTS_DIR = Path("data/processed/mode_mix_post_audit")
FOLLOWUPS = RESULTS_DIR / "followups"


def checked_results(root=RESULTS_DIR):
    """Check step 12 first, then any requested follow-up against that run."""
    for directory in dict.fromkeys([RESULTS_DIR, root]):
        if not (directory / "run_status.json").exists():
            raise RuntimeError(f"No local run in {directory}. Run step 12 and the requested analyses first.")
        batch = current_result_dir(directory)
        require_matching_inputs(batch)
    return batch


@contextmanager
def followup(script, files, *, extra=(), root=None):
    script = Path("src") / Path(script).name
    if root is None:
        root = FOLLOWUPS / script.stem
    inputs = [RESULTS_DIR / "run_status.json", script, *extra]
    with publish_batch(root, files, inputs) as dest:
        primary = checked_results()
        yield dest, primary
        if checked_results() != primary:
            raise RuntimeError("Step 12 changed during analysis. Rerun this follow-up.")
    print("Results saved to", checked_results(root))


def load_inputs(results_dir=None):
    if results_dir is None:
        results_dir = checked_results()
    identifiers = {"ccn": str}
    cohort = pd.read_csv(results_dir / "cohort_private.csv", dtype=identifiers).set_index("ccn")
    members = pd.read_csv(results_dir / "model_membership_private.csv", dtype=identifiers)
    primary = pd.read_csv(results_dir / "primary_12.csv", dtype=identifiers).set_index(["outcome", "term"])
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
