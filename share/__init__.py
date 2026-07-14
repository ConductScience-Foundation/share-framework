"""SHARE Framework — A universal metric for scientific data sharing quality."""

from .rubrics import (
    BETA_RUBRIC_VERSION,
    LEGACY_RUBRIC_VERSION,
    ContractIntegrityError,
    RubricMetadata,
    available_rubrics,
)
from .scorer import SHAREScorer, SHAREResult, VersionedSHAREResult
from .signals import SignalMapping
from .version import __version__

__all__ = [
    "BETA_RUBRIC_VERSION",
    "LEGACY_RUBRIC_VERSION",
    "ContractIntegrityError",
    "RubricMetadata",
    "SHAREScorer",
    "SHAREResult",
    "SignalMapping",
    "VersionedSHAREResult",
    "__version__",
    "available_rubrics",
]
