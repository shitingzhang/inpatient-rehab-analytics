"""Record input and output hashes for the CMS cleaning and database steps."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import tempfile

RAW = tuple('data/raw/' + name for name in (
    'pac_irf_by_provider.csv', 'irf_general_information.csv',
    'irf_provider_data.csv', 'irf_conditions.csv'))
CLEAN = tuple('data/processed/' + name for name in (
    'clean_facility_cohort.csv', 'irf_qrp_long_clean.csv', 'ccn_crosswalk.csv',
    'pac_national_state_reference.csv', 'irf_measure_periods.csv', 'audit_log.csv'))
HELPER = 'src/_infra/input_provenance.py'
CLEAN_INPUTS = RAW + ('src/clean_data.py', HELPER)
CLEAN_RECEIPT = 'data/processed/clean_provenance.json'
DB_RECEIPT = 'data/processed/database_provenance.json'
DB = 'data/processed/irf_analytics.db'
SCHEMA = 'sql/schema.sql'
DB_INPUTS = CLEAN_INPUTS + CLEAN + (CLEAN_RECEIPT, 'src/build_database.py', SCHEMA)
LOCK = 'data/processed/.source-chain.lock'


def digest(path):
    with Path(path).open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def snapshot(root, names):
    return {name: digest(root / name) for name in names}


def require_closed_database(path):
    if any(Path(str(path) + suffix).exists() for suffix in ('-wal', '-shm', '-journal')):
        raise RuntimeError('Database has an active journal. Close writers first.')


def write_json(path, data):
    """Readers see either the old complete record or the new one."""
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".status-") as tmp:
        pending = Path(tmp) / path.name
        with pending.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        pending.replace(path)


@contextmanager
def writer_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.touch(exist_ok=False)
    except FileExistsError as exc:
        raise RuntimeError(f"Check for an active or interrupted run at {path}") from exc
    try:
        path.write_text(str(os.getpid()), encoding="utf-8")
        yield
    finally:
        path.unlink()


def validate_receipt(root, name, stage, inputs, outputs):
    try:
        saved = json.loads((root / name).read_text(encoding="utf-8"))
        if saved["format_version"] != 1 or saved["stage"] != stage or saved["status"] != "success":
            raise ValueError(f"Incomplete {stage} step")
        if saved["inputs"] != snapshot(root, inputs) or saved["outputs"] != snapshot(root, outputs):
            raise ValueError(f"{stage} inputs or outputs changed")
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise RuntimeError(f"Check {name} and rerun python run.py. {exc}") from exc


def validate_clean(root):
    return validate_receipt(root, CLEAN_RECEIPT, 'clean', CLEAN_INPUTS, CLEAN)


def require_database(root=Path('.')):
    root = Path(root).resolve()
    if (root / LOCK).exists():
        raise RuntimeError('Source chain is being rebuilt; wait for cleaning and database creation to finish.')
    require_closed_database(root / DB)
    validate_clean(root)
    validate_receipt(root, DB_RECEIPT, 'database', DB_INPUTS, (DB,))


@contextmanager
def recorded_stage(stage, root=Path(".")):
    """A stage is usable only after all files have been written and checked."""
    stages = {
        "clean": (CLEAN_RECEIPT, CLEAN_INPUTS, CLEAN),
        "database": (DB_RECEIPT, DB_INPUTS, (DB,)),
    }
    receipt, inputs, outputs = stages[stage]
    state = {"format_version": 1, "stage": stage, "status": "incomplete"}
    with writer_lock(root / LOCK):
        write_json(root / receipt, state)
        if stage == "database":
            validate_clean(root)
        before = snapshot(root, inputs)

        def unchanged():
            if snapshot(root, inputs) != before:
                raise RuntimeError(f"Inputs changed during {stage}. Rerun python run.py.")

        yield unchanged
        result = snapshot(root, outputs)
        unchanged()
        state.update(status="success", inputs=before, outputs=result)
        write_json(root / receipt, state)


def verify_downloads():
    # Compare against the public snapshot before rebuilding any local outputs.
    missing = [name for name in RAW if not Path(name).is_file()]
    guide = 'See docs/study_design.md (Source files) for CMS downloads and filenames.'
    if missing:
        raise SystemExit('Missing CMS files: ' + ', '.join(missing) + '\n' + guide)
    audit = Path('data/processed/mode_mix_post_audit/data_audit.json')
    expected = json.loads(audit.read_text(encoding='utf-8'))['source_sha256']
    changed = [p for p, digest in snapshot(Path('.'), RAW).items() if expected.get(p) != digest]
    if changed:
        raise SystemExit('CMS files differ from the published inputs: ' + ', '.join(changed) + '\n' + guide)
    print('All four CMS files match the published SHA-256 hashes.')


if __name__ == "__main__":
    verify_downloads()
