"""SHARE Score Engine — computes versioned five-bucket SHARE scores.

Legacy prototype scoring formula (the no-argument compatibility path):
  S (Stewardship):   5 signals x 4 pts = 20 max
  H (Harmonization): 5 signals x 4 pts = 20 max
  A (Access):        value-weighted     = 20 max
  R (Reuse):         log-scaled         = 20 max
  E (Engagement):    5 signals x 4 pts  = 20 max
  Total SHARE = S + H + A + R + E (0-100)
"""

import math
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any, Dict, List, Optional

from .result_contract import (
    RESULT_CONTRACT_FILENAME,
    build_canonical_result,
    verify_result_contract_schema,
)

from .rubrics import (
    BETA_RUBRIC_VERSION,
    LEGACY_RUBRIC_VERSION,
    RubricDefinition,
    RubricMetadata,
    available_rubrics,
    load_beta_rubric,
)
from .signals import (
    ACCESS_SIGNALS,
    ACCESS_WEIGHTS,
    ENGAGEMENT_SIGNALS,
    HARMONIZATION_SIGNALS,
    STEWARDSHIP_SIGNALS,
    SignalMapping,
)
from .version import __version__


@lru_cache(maxsize=1)
def _load_result_contract_schema() -> Dict[str, Any]:
    raw = (
        resources.files("share.contracts")
        .joinpath(RESULT_CONTRACT_FILENAME)
        .read_bytes()
    )
    return verify_result_contract_schema(raw)


@dataclass
class SHAREResult:
    """Legacy prototype result for scoring a single dataset.

    Its representation and ``as_dict()`` output remain unchanged for 0.1.0
    compatibility. Version labels are exposed as properties.
    """

    S: float  # Stewardship (0-20)
    H: float  # Harmonization (0-20)
    A: float  # Access (0-20)
    R: float  # Reuse (0-20)
    E: float  # Engagement (0-20)
    total: float  # Sum (0-100)

    def __repr__(self) -> str:
        return (
            f"SHAREResult(S={self.S}, H={self.H}, A={self.A}, "
            f"R={self.R}, E={self.E}, total={self.total})"
        )

    def as_dict(self) -> Dict[str, float]:
        return {
            "S": self.S,
            "H": self.H,
            "A": self.A,
            "R": self.R,
            "E": self.E,
            "total": self.total,
        }

    @property
    def non_reuse_score(self) -> float:
        """Deposit-time score (excludes outcome-based Reuse bucket)."""
        return self.S + self.H + self.A + self.E

    @property
    def package_version(self) -> str:
        return __version__

    @property
    def rubric_version(self) -> str:
        return LEGACY_RUBRIC_VERSION

    @property
    def rubric_status(self) -> str:
        return "legacy_prototype"


@dataclass
class VersionedSHAREResult(SHAREResult):
    """A score with the full provenance of an explicit rubric contract."""

    metadata: RubricMetadata
    signal_states: Dict[str, str]
    signal_evidence: Dict[str, List[Dict[str, Any]]]
    reported_unscored: Dict[str, Optional[int]]
    canonical_result: Dict[str, Any]

    def __repr__(self) -> str:
        return (
            f"VersionedSHAREResult(rubric={self.rubric_version!r}, "
            f"status={self.rubric_status!r}, S={self.S}, H={self.H}, "
            f"A={self.A}, R={self.R}, E={self.E}, total={self.total})"
        )

    def as_dict(self) -> Dict[str, Any]:
        """Return a detached canonical SHARE score-result document."""
        return deepcopy(self.canonical_result)

    @property
    def result_contract_version(self) -> str:
        return self.canonical_result["result_contract"]["version"]

    @property
    def package_version(self) -> str:
        return self.metadata.package_version

    @property
    def rubric_version(self) -> str:
        return self.metadata.rubric_version

    @property
    def rubric_status(self) -> str:
        return self.metadata.rubric_status

    @property
    def rubric_fingerprint(self) -> str:
        """Semantic fingerprint of signal meanings and scoring rules."""
        return self.metadata.semantic_contract_sha256

    @property
    def evaluation_signal_id_fingerprint(self) -> str:
        """Historical evaluation fingerprint over signal IDs only."""
        return self.metadata.evaluation_signal_id_sha256

    @property
    def deposit_time_score(self) -> float:
        """All candidate signals are deposit-time, so this is the total."""
        return self.total

    @property
    def non_reuse_score(self) -> float:
        """Compatibility alias; Reusability is deposit-time in this rubric."""
        return self.total


class SHAREScorer:
    """Scores datasets using the SHARE Framework.

    Can operate in three modes:
    1. Legacy flat dict mode (default): Pass a dict with prototype signal keys
       (e.g., {"has_consent": True, "citation_count": 42})
    2. Legacy mapping mode: Provide a SignalMapping to translate repository-specific
       metadata into SHARE signals.
    3. Explicit SHARE 2.0 beta mode: Pass ``rubric="2.0.0-beta.1"`` and
       already-measured canonical S1–E5 tri-state signal values.
    """

    # Log base for reuse scaling: 10,000 reuse events = 20 points
    REUSE_LOG_BASE = 10_000

    def __init__(
        self,
        mapping: Optional[SignalMapping] = None,
        *,
        rubric: Optional[str] = None,
    ):
        selected_rubric = LEGACY_RUBRIC_VERSION if rubric is None else rubric
        if selected_rubric not in available_rubrics():
            choices = ", ".join(repr(value) for value in available_rubrics())
            raise ValueError(
                f"unsupported SHARE rubric {selected_rubric!r}; choose {choices}"
            )
        if selected_rubric == BETA_RUBRIC_VERSION and mapping is not None:
            raise ValueError(
                "SHARE 2.0 beta accepts measured canonical signal IDs; "
                "repository-specific SignalMapping adapters are not supported"
            )
        self.mapping = mapping
        self.rubric = selected_rubric
        self._rubric_definition: Optional[RubricDefinition] = (
            load_beta_rubric() if selected_rubric == BETA_RUBRIC_VERSION else None
        )

    @property
    def rubric_metadata(self) -> Dict[str, Any]:
        """Describe the selected scorer without scoring a record."""
        if self._rubric_definition is not None:
            return self._rubric_definition.metadata.as_dict()
        return {
            "package_version": __version__,
            "rubric_version": LEGACY_RUBRIC_VERSION,
            "rubric_status": "legacy_prototype",
            "adopted": False,
            "live": False,
        }

    def score(self, record: Dict[str, Any]) -> SHAREResult:
        """Score a dataset record.

        Args:
            record: Legacy mode expects prototype metadata keys such as
                    ``has_consent``. The 2.0 beta expects canonical S1-E5
                    values, explicit terminal-state strings, or structured
                    decisions with evidence receipts. It may also use the
                    strict record envelope and reported outcome fields.

        Returns:
            A legacy ``SHAREResult`` or provenance-rich
            ``VersionedSHAREResult`` with per-bucket and total scores.
        """
        if self._rubric_definition is not None:
            return self._score_beta(record)
        if self.mapping:
            return self._score_with_mapping(record)
        return self._score_flat(record)

    def score_record(self, record: Dict[str, Any]) -> SHAREResult:
        """Alias for score()."""
        return self.score(record)

    def score_batch(self, records: List[Dict[str, Any]]) -> List[SHAREResult]:
        """Score multiple records."""
        return [self.score(r) for r in records]

    def compute_s_index(self, results: List[SHAREResult]) -> int:
        """Compute the S-Index from a list of SHARE results.

        S-Index = max(k) where the researcher has k datasets
        with SHARE score >= k.
        """
        scores = sorted([r.total for r in results], reverse=True)
        s_index = 0
        for i, score in enumerate(scores):
            if score >= (i + 1):
                s_index = i + 1
            else:
                break
        return s_index

    # --- Internal scoring methods ---

    def _score_beta(self, record: Dict[str, Any]) -> VersionedSHAREResult:
        """Score canonical terminal states under the fixed beta contract."""
        definition = self._rubric_definition
        if definition is None:  # pragma: no cover - guarded by score()
            raise RuntimeError("SHARE 2.0 beta rubric is not selected")

        _load_result_contract_schema()
        canonical_result = build_canonical_result(
            record,
            manifest=definition.manifest,
            producer_name="share-framework",
            producer_version=__version__,
        )
        per_bucket = canonical_result["scoring"]["per_bucket"]
        bucket_scores = {
            bucket_id: float(per_bucket[bucket_id]["score"]) for bucket_id in "SHARE"
        }
        total = float(canonical_result["scoring"]["share_score"])
        signal_states = {
            signal["id"]: signal["state"] for signal in canonical_result["signals"]
        }
        signal_evidence = {
            signal["id"]: deepcopy(signal["evidence"])
            for signal in canonical_result["signals"]
        }
        reported_unscored = dict(canonical_result["reported_unscored"])

        return VersionedSHAREResult(
            S=bucket_scores["S"],
            H=bucket_scores["H"],
            A=bucket_scores["A"],
            R=bucket_scores["R"],
            E=bucket_scores["E"],
            total=total,
            metadata=definition.metadata,
            signal_states=signal_states,
            signal_evidence=signal_evidence,
            reported_unscored=reported_unscored,
            canonical_result=canonical_result,
        )

    def _score_flat(self, record: Dict[str, Any]) -> SHAREResult:
        """Score from a flat dict with standard signal keys."""
        S = self._score_boolean_bucket(record, STEWARDSHIP_SIGNALS)
        H = self._score_boolean_bucket(record, HARMONIZATION_SIGNALS)
        A = self._score_access(record)
        R = self._score_reuse(record)
        E = self._score_boolean_bucket(record, ENGAGEMENT_SIGNALS)
        total = round(S + H + A + R + E, 1)
        return SHAREResult(S=S, H=H, A=A, R=R, E=E, total=total)

    def _score_with_mapping(self, record: Dict[str, Any]) -> SHAREResult:
        """Score using a SignalMapping to extract signals from raw metadata."""
        m = self.mapping

        # Stewardship
        s_signals = (
            [fn(record) for fn in m.stewardship.values()] if m.stewardship else []
        )
        S = 4 * sum(bool(s) for s in s_signals)

        # Harmonization
        h_signals = (
            [fn(record) for fn in m.harmonization.values()] if m.harmonization else []
        )
        H = 4 * sum(bool(s) for s in h_signals)

        # Access — mapping functions should return booleans for standard access signals
        if m.access:
            a_total = 0
            for key, fn in m.access.items():
                weight = ACCESS_WEIGHTS.get(key, 4)
                if fn(record):
                    a_total += weight
            A = min(20, a_total)
        else:
            A = 0

        # Reuse — mapping should have a "reuse_count" function returning a number
        if m.reuse and "reuse_count" in m.reuse:
            count = m.reuse["reuse_count"](record) or 0
            R = self._log_scale_reuse(count)
        else:
            R = 0.0

        # Engagement
        e_signals = [fn(record) for fn in m.engagement.values()] if m.engagement else []
        E = 4 * sum(bool(s) for s in e_signals)

        total = round(S + H + A + R + E, 1)
        return SHAREResult(S=S, H=H, A=A, R=R, E=E, total=total)

    @staticmethod
    def _score_boolean_bucket(record: Dict[str, Any], signals: List[str]) -> int:
        """Score a bucket with 5 boolean signals x 4 pts each."""
        return 4 * sum(1 for sig in signals if record.get(sig))

    @staticmethod
    def _score_access(record: Dict[str, Any]) -> int:
        """Score the Access bucket (value-weighted, 20 max)."""
        total = 0
        for sig in ACCESS_SIGNALS:
            if record.get(sig):
                total += ACCESS_WEIGHTS[sig]
        return min(20, total)

    def _score_reuse(self, record: Dict[str, Any]) -> float:
        """Score the Reuse bucket (log-scaled, 20 max)."""
        count = (
            (record.get("citation_count") or 0)
            + (record.get("download_count") or 0)
            + (record.get("derived_count") or 0)
        )
        return self._log_scale_reuse(count)

    @classmethod
    def _log_scale_reuse(cls, count: int) -> float:
        """Log-scale reuse count to 0-20 range."""
        if count <= 0:
            return 0.0
        return min(
            20.0,
            round(20.0 * math.log10(count + 1) / math.log10(cls.REUSE_LOG_BASE), 1),
        )
