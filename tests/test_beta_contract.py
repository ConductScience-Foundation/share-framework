import hashlib
import json
import re
from pathlib import Path

import share
from share.rubrics import (
    BETA_CONTRACT_FILE_SHA256,
    BETA_RUBRIC_VERSION,
    load_beta_rubric,
)


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "share" / "contracts" / "share-rubric-2.0.0-beta.1.json"


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def test_bundled_contract_matches_pinned_file_and_semantic_hashes():
    raw = CONTRACT_PATH.read_bytes()
    manifest = json.loads(raw)
    canonical_contract = json.dumps(
        manifest["contract"], sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    expected_semantic_sha256 = manifest["fingerprints"]["semantic_contract_sha256"]

    assert _sha256(raw) == BETA_CONTRACT_FILE_SHA256
    assert _sha256(canonical_contract) == expected_semantic_sha256


def test_contract_shape_and_signal_id_fingerprint_are_verified():
    definition = load_beta_rubric()
    signal_id_payload = json.dumps(
        sorted(definition.signal_ids), separators=(",", ":")
    ).encode("utf-8")

    assert tuple(definition.bucket_signal_ids) == tuple("SHARE")
    assert all(len(ids) == 5 for ids in definition.bucket_signal_ids.values())
    assert len(definition.signal_ids) == len(set(definition.signal_ids)) == 25
    assert _sha256(signal_id_payload) == (
        definition.metadata.evaluation_signal_id_sha256
    )
    assert definition.metadata.denominator == 25
    assert definition.metadata.points_per_signal == 4


def test_package_and_contract_versions_are_synchronized():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    project_section = re.search(r"(?ms)^\[project\]\s*(.*?)(?=^\[|\Z)", pyproject)
    assert project_section is not None
    project_version = re.search(
        r'(?m)^version\s*=\s*"([^"]+)"', project_section.group(1)
    )
    assert project_version is not None

    metadata = load_beta_rubric().metadata
    assert project_version.group(1) == share.__version__ == "0.2.0"
    assert metadata.package_version == share.__version__
    assert metadata.rubric_version == BETA_RUBRIC_VERSION
    assert metadata.prose_specification_version == "2.0.3"
    assert metadata.validation_suite_version == "2.8.0"
