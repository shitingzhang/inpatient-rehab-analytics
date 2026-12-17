"""Save result files together and track which run completed successfully."""
from contextlib import contextmanager
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import tempfile
import uuid

from src._infra.input_provenance import DB, DB_INPUTS, DB_RECEIPT, digest, require_closed_database, write_json, writer_lock


def now():
    return datetime.now(timezone.utc).isoformat()


def validate_batch(root, reference):
    root = Path(root).resolve()
    relative = reference.get('directory', '')
    if not isinstance(relative, str) or not re.fullmatch(r'runs/[A-Za-z0-9_-]+', relative):
        raise ValueError('Invalid model batch directory')
    batch = (root / relative).resolve()
    if not batch.is_relative_to(root):
        raise ValueError('Model batch escapes output root')
    manifest_path = batch / 'manifest.json'
    if manifest_path.resolve().parent != batch or digest(manifest_path) != reference.get('manifest_sha256'):
        raise ValueError('Model manifest checksum/path mismatch')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest.get('format_version') != 1 or manifest.get('run_id') != batch.name:
        raise ValueError('Invalid model manifest')
    files = manifest.get('files', [])
    names = [item['filename'] for item in files]
    if not names or len(names) != len(set(names)):
        raise ValueError('Empty or duplicate model outputs')
    if set(p.name for p in batch.iterdir()) != set(names) | {'manifest.json'}:
        raise ValueError('Missing or unexpected model output')
    for item in files:
        name = item['filename']
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', name) or name == 'manifest.json':
            raise ValueError('Invalid output name')
        path = batch / name
        if path.resolve().parent != batch or digest(path) != item['sha256']:
            raise ValueError(f'Model output checksum/path mismatch: {name}')
    return batch


def current_result_dir(root, *, allow_previous=False):
    """A failed run requires explicit historical access."""
    root = Path(root)
    status = json.loads((root / "run_status.json").read_text(encoding="utf-8"))
    ref = status.get("current_batch")
    if not allow_previous:
        if status.get("status") != "success":
            raise RuntimeError("Latest attempt did not succeed. Rerun the analysis.")
        if not ref or ref.get("directory") != "runs/" + status["attempt_id"]:
            raise ValueError("Latest attempt does not match the selected batch")
    if not ref:
        raise RuntimeError("No successful run available.")
    return validate_batch(root, ref)


def last_successful_result_dir(root):
    return current_result_dir(root, allow_previous=True)


def model_inputs(script):
    # construct() checks the database receipts inside the recorded attempt.
    return [*DB_INPUTS, DB_RECEIPT, DB, 'src/cohort.py',
            'src/regression.py', 'src/_infra/model_publication.py', 'src/_infra/results.py', script]


def fingerprint_inputs(paths):
    result = {}
    for path in paths:
        path = Path(path)
        if path.suffix == '.db':
            require_closed_database(path)
        result[path.as_posix()] = digest(path)
    return result


def require_matching_inputs(batch):
    """Reject stale analyses, including follow-ups from an earlier main analysis."""
    saved = json.loads((batch / 'manifest.json').read_text(encoding='utf-8'))['inputs']
    for key, value in fingerprint_inputs(saved).items():
        if saved[key] != value:
            raise RuntimeError(f'Input changed: {key}. Rerun the analysis in {batch.parent.parent}.')


def finish_run(stage, run_id, inputs, expected):
    """Verify all outputs before moving the folder into runs/."""
    if {p.name for p in stage.iterdir()} != set(expected):
        raise ValueError("Model output set differs from the required files")
    files = [{"filename": p.name, "sha256": digest(p), "bytes": p.stat().st_size}
             for p in sorted(stage.iterdir())]
    packages = ("numpy", "pandas", "scipy", "statsmodels")
    versions = {pkg: importlib.metadata.version(pkg) for pkg in packages}
    manifest = dict(format_version=1, run_id=run_id, completed_utc=now(), inputs=inputs,
                    files=files, environment={"python": sys.version, **versions})
    write_json(stage / "manifest.json", manifest)
    batch = stage.parent / "runs" / run_id
    batch.parent.mkdir(exist_ok=True)
    stage.rename(batch)
    ref = {"directory": f"runs/{run_id}", "manifest_sha256": digest(batch / "manifest.json")}
    validate_batch(batch.parent.parent, ref)
    return ref


@contextmanager
def publish_batch(root, expected_files, inputs):
    """Keep the previous files, but never treat them as a new result on failure."""
    root = Path(root).resolve()
    path = root / "run_status.json"
    with writer_lock(root / ".writer.lock"):
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        previous = old.get("current_batch")
        if previous:
            validate_batch(root, previous)
        run_id = uuid.uuid4().hex
        status = dict(format_version=1, attempt_id=run_id, started_utc=now(),
                      status="incomplete", current_batch=previous)
        write_json(path, status)
        try:
            before = fingerprint_inputs(inputs)
            stage = Path(tempfile.mkdtemp(dir=root, prefix=".staging-"))
            yield stage
            if fingerprint_inputs(inputs) != before:
                raise RuntimeError("Model inputs changed during analysis")
            ref = finish_run(stage, run_id, before, expected_files)
        except BaseException as exc:
            status.update(status="failed", completed_utc=now(), error=str(exc))
            write_json(path, status)
            raise
        status.update(status="success", completed_utc=now(), current_batch=ref)
        write_json(path, status)
