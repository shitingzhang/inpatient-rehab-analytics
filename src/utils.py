"""Check the CMS downloads and record the software used for the main study."""

from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform

OUTPUT = Path("outputs")
DB = Path("data/processed/irf_analytics.db")
AUDIT = Path(__file__).resolve().parents[1] / "data/processed/mode_mix_post_audit/data_audit.json"


def digest(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def check_inputs():
    expected = json.loads(AUDIT.read_text(encoding="utf-8"))["source_sha256"]
    missing = [name for name in expected if not Path(name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing CMS files: {', '.join(missing)}. See docs/study_design.md")
    hashes = {name: digest(name) for name in expected}
    for name in expected:
        if hashes[name] != expected[name]:
            raise ValueError(f"Wrong CMS download: {name}. See docs/study_design.md")
    return hashes


def save_metadata(hashes):
    metadata = {
        "time": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "packages": {name: version(name) for name in ["pandas", "numpy", "statsmodels"]},
        "source_sha256": hashes,
    }
    (OUTPUT / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
