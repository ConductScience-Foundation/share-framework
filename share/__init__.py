"""SHARE Framework — A universal metric for scientific data sharing quality."""

from .rubrics import (
    BETA_RUBRIC_VERSION,
    LEGACY_RUBRIC_VERSION,
    ContractIntegrityError,
    RubricMetadata,
    available_rubrics,
)
from .result_contract import (
    RESULT_CONTRACT_VERSION,
    TERMINAL_STATES,
    ScoreResultContractError,
    validate_canonical_result,
)
from .scorer import SHAREScorer, SHAREResult, VersionedSHAREResult
from .signals import SignalMapping
from .version import __version__

__all__ = [
    "BETA_RUBRIC_VERSION",
    "LEGACY_RUBRIC_VERSION",
    "ContractIntegrityError",
    "RubricMetadata",
    "RESULT_CONTRACT_VERSION",
    "SHAREScorer",
    "SHAREResult",
    "ScoreResultContractError",
    "SignalMapping",
    "TERMINAL_STATES",
    "VersionedSHAREResult",
    "__version__",
    "available_rubrics",
    "validate_canonical_result",
]
