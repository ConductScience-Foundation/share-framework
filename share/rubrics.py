"""Versioned rubric contracts and integrity checks."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from types import MappingProxyType
from typing import Any, Dict, Mapping, Tuple

from .version import __version__


LEGACY_RUBRIC_VERSION = "legacy-prototype-0.1.0"
BETA_RUBRIC_VERSION = "2.0.0-beta.1"
BETA_CONTRACT_FILENAME = "share-rubric-2.0.0-beta.1.json"
BETA_CONTRACT_FILE_SHA256 = (
    "18a10ca798eacf502519933a08c68ab35457e301580b855471862816c47f638b"
)


class ContractIntegrityError(ValueError):
    """A bundled rubric contract does not match its synchronized definition."""


@dataclass(frozen=True)
class RubricMetadata:
    """Version and provenance metadata attached to a versioned score."""

    package_version: str
    manifest_version: str
    rubric_version: str
    rubric_status: str
    adopted: bool
    live: bool
    denominator: int
    points_per_signal: int
    evaluation_signal_id_sha256: str
    semantic_contract_sha256: str
    contract_file_sha256: str
    prose_specification_version: str
    validation_suite_version: str
    source: Mapping[str, Any]
    evidence: Mapping[str, Any]

    def as_dict(self) -> Dict[str, Any]:
        """Return serialization-safe metadata."""
        return {
            "package_version": self.package_version,
            "manifest_version": self.manifest_version,
            "rubric_version": self.rubric_version,
            "rubric_status": self.rubric_status,
            "adopted": self.adopted,
            "live": self.live,
            "denominator": self.denominator,
            "points_per_signal": self.points_per_signal,
            "evaluation_signal_id_sha256": self.evaluation_signal_id_sha256,
            "semantic_contract_sha256": self.semantic_contract_sha256,
            "contract_file_sha256": self.contract_file_sha256,
            "prose_specification_version": self.prose_specification_version,
            "validation_suite_version": self.validation_suite_version,
            "source": _thaw_json(self.source),
            "evidence": _thaw_json(self.evidence),
        }


@dataclass(frozen=True)
class RubricDefinition:
    """Verified scoring structure derived from a bundled contract."""

    metadata: RubricMetadata
    manifest: Mapping[str, Any]
    bucket_signal_ids: Mapping[str, Tuple[str, ...]]
    signal_ids: Tuple[str, ...]
    reported_unscored: Tuple[str, ...]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_json_sha256(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return _sha256(payload.encode("utf-8"))


def _freeze_json(value: Any) -> Any:
    """Recursively freeze JSON data retained by the cached contract."""
    if isinstance(value, dict):
        return MappingProxyType(
            {key: _freeze_json(item) for key, item in value.items()}
        )
    if isinstance(value, list):
        return tuple(_freeze_json(item) for item in value)
    return value


def _thaw_json(value: Any) -> Any:
    """Return mutable JSON-compatible copies for public serialization."""
    if isinstance(value, Mapping):
        return {key: _thaw_json(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json(item) for item in value]
    return value


def _read_beta_contract_bytes() -> bytes:
    return (
        resources.files("share.contracts").joinpath(BETA_CONTRACT_FILENAME).read_bytes()
    )


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractIntegrityError(message)


@lru_cache(maxsize=1)
def load_beta_rubric() -> RubricDefinition:
    """Load and verify the bundled, non-adopted SHARE 2.0 beta contract."""
    raw = _read_beta_contract_bytes()
    file_sha256 = _sha256(raw)
    _require(
        file_sha256 == BETA_CONTRACT_FILE_SHA256,
        "bundled SHARE 2.0 beta contract is not the exact synchronized file",
    )

    manifest = json.loads(raw.decode("utf-8"))
    contract = manifest.get("contract") or {}
    fingerprints = manifest.get("fingerprints") or {}
    versions = manifest.get("versions") or {}

    semantic_sha256 = _canonical_json_sha256(contract)
    _require(
        semantic_sha256 == fingerprints.get("semantic_contract_sha256"),
        "SHARE 2.0 beta semantic contract fingerprint does not match",
    )
    _require(
        contract.get("version") == BETA_RUBRIC_VERSION,
        "SHARE 2.0 beta contract version moved",
    )
    _require(
        versions.get("rubric") == BETA_RUBRIC_VERSION,
        "SHARE 2.0 beta version metadata disagrees with the contract",
    )
    _require(
        contract.get("status") == "validated_candidate",
        "SHARE 2.0 beta must remain a validated candidate in this release",
    )
    _require(
        contract.get("adopted") is False and contract.get("live") is False,
        "SHARE 2.0 beta cannot be treated as adopted or live",
    )
    _require(
        contract.get("denominator") == 25 and contract.get("points_per_signal") == 4,
        "SHARE 2.0 beta scoring math moved from fixed /25 at four points each",
    )
    _require(
        contract.get("unsupported_signal_scores") == 0
        and contract.get("non_evaluable_signal_scores") == 0,
        "unsupported and non-evaluable SHARE 2.0 beta signals must score zero",
    )

    buckets = contract.get("buckets") or []
    _require(
        [bucket.get("id") for bucket in buckets] == list("SHARE"),
        "SHARE 2.0 beta must contain S, H, A, R, E buckets in canonical order",
    )
    bucket_signal_ids = {
        bucket["id"]: tuple(signal["id"] for signal in bucket.get("signals", []))
        for bucket in buckets
    }
    _require(
        all(len(signal_ids) == 5 for signal_ids in bucket_signal_ids.values()),
        "SHARE 2.0 beta must contain exactly five signals per bucket",
    )
    signal_ids = tuple(
        signal_id for bucket_id in "SHARE" for signal_id in bucket_signal_ids[bucket_id]
    )
    _require(
        len(signal_ids) == 25 and len(set(signal_ids)) == 25,
        "SHARE 2.0 beta must contain 25 unique canonical signal IDs",
    )
    for bucket_id, ids in bucket_signal_ids.items():
        _require(
            ids == tuple(f"{bucket_id}{index}" for index in range(1, 6)),
            f"{bucket_id} bucket signal IDs are not canonical",
        )

    evaluation_payload = json.dumps(sorted(signal_ids), separators=(",", ":"))
    evaluation_sha256 = _sha256(evaluation_payload.encode("utf-8"))
    _require(
        evaluation_sha256 == fingerprints.get("evaluation_signal_id_sha256"),
        "SHARE 2.0 beta evaluation signal-ID fingerprint does not match",
    )

    metadata = RubricMetadata(
        package_version=__version__,
        manifest_version=manifest["manifest_version"],
        rubric_version=contract["version"],
        rubric_status=contract["status"],
        adopted=contract["adopted"],
        live=contract["live"],
        denominator=contract["denominator"],
        points_per_signal=contract["points_per_signal"],
        evaluation_signal_id_sha256=evaluation_sha256,
        semantic_contract_sha256=semantic_sha256,
        contract_file_sha256=file_sha256,
        prose_specification_version=versions["prose_specification"],
        validation_suite_version=versions["validation_suite"],
        source=_freeze_json(manifest.get("source") or {}),
        evidence=_freeze_json(manifest.get("evidence") or {}),
    )
    return RubricDefinition(
        metadata=metadata,
        manifest=_freeze_json(manifest),
        bucket_signal_ids=MappingProxyType(bucket_signal_ids),
        signal_ids=signal_ids,
        reported_unscored=tuple(contract.get("reported_unscored") or ()),
    )


def available_rubrics() -> Tuple[str, ...]:
    """Return accepted values for ``SHAREScorer(rubric=...)``."""
    return (LEGACY_RUBRIC_VERSION, BETA_RUBRIC_VERSION)
