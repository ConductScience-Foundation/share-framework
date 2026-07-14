import pytest

from share import (
    BETA_RUBRIC_VERSION,
    LEGACY_RUBRIC_VERSION,
    SHAREScorer,
    SHAREResult,
    SignalMapping,
    VersionedSHAREResult,
)


def _canonical_signals(value=None):
    return {f"{bucket}{index}": value for bucket in "SHARE" for index in range(1, 6)}


def test_no_argument_scorer_preserves_legacy_result_behavior():
    result = SHAREScorer().score(
        {
            "has_consent": True,
            "has_deidentification": True,
            "has_temporal_coverage": True,
            "has_contributors": True,
            "has_methods": True,
            "has_contributor_pids": True,
            "has_references": True,
            "has_description": True,
            "is_open_access": True,
            "has_license": True,
            "is_permissive_license": True,
            "has_download_url": True,
            "citation_count": 42,
            "has_related_publications": True,
            "has_funding": True,
            "has_version": True,
            "has_keywords": True,
        }
    )

    assert type(result) is SHAREResult
    assert repr(result) == ("SHAREResult(S=16, H=16, A=20, R=8.2, E=16, total=76.2)")
    assert result.as_dict() == {
        "S": 16,
        "H": 16,
        "A": 20,
        "R": 8.2,
        "E": 16,
        "total": 76.2,
    }
    assert result.rubric_version == LEGACY_RUBRIC_VERSION


def test_beta_requires_explicit_opt_in():
    signals = _canonical_signals(False)
    signals["S1"] = True

    assert SHAREScorer().score(signals).total == 0
    assert SHAREScorer(rubric=BETA_RUBRIC_VERSION).score(signals).total == 4.0


def test_beta_scores_all_25_tri_state_signals_at_four_points_each():
    result = SHAREScorer(rubric=BETA_RUBRIC_VERSION).score(_canonical_signals(True))

    assert isinstance(result, VersionedSHAREResult)
    assert (result.S, result.H, result.A, result.R, result.E) == (
        20.0,
        20.0,
        20.0,
        20.0,
        20.0,
    )
    assert result.total == result.deposit_time_score == 100.0


def test_beta_treats_false_none_and_missing_as_zero_without_reweighting():
    signals = {"S1": True, "S2": False, "S3": None, "R5": True}
    result = SHAREScorer(rubric=BETA_RUBRIC_VERSION).score(signals)

    assert (result.S, result.H, result.A, result.R, result.E) == (
        4.0,
        0.0,
        0.0,
        4.0,
        0.0,
    )
    assert result.total == 8.0
    assert result.signal_states["S3"] == "not_evaluable"
    assert result.signal_states["E5"] == "source_missing"
    assert result.metadata.denominator == 25


def test_beta_reports_outcomes_but_excludes_them_from_score():
    signals = _canonical_signals(False)
    signals.update(
        {
            "view_count": 9_000_000,
            "downloads": 8_000_000,
            "citation_count": 7_000_000,
            "derived_count": 6_000_000,
            "mentions": 5_000_000,
        }
    )
    result = SHAREScorer(rubric=BETA_RUBRIC_VERSION).score(signals)

    assert result.total == 0.0
    assert result.reported_unscored == {
        "views": 9_000_000,
        "downloads": 8_000_000,
        "citations": 7_000_000,
        "derivatives": 6_000_000,
        "mentions": 5_000_000,
    }


def test_beta_result_exposes_status_versions_and_fingerprints():
    result = SHAREScorer(rubric=BETA_RUBRIC_VERSION).score({})
    payload = result.as_dict()

    assert result.rubric_status == "validated_candidate"
    assert result.metadata.adopted is False
    assert result.metadata.live is False
    assert result.rubric_fingerprint == (
        "f0560741d2014d541a6a5f322985613e92b5c997d4128145f64c7b915e9438a8"
    )
    assert result.evaluation_signal_id_fingerprint == (
        "2d71498895ccafbca8bcb80122f165222f9b7baa4809a41cf0903d099a29e012"
    )
    assert payload["rubric"]["version"] == BETA_RUBRIC_VERSION
    assert payload["result_contract"]["version"] == "1.0.0"

    payload["rubric"]["status"] = "CHANGED"
    assert result.metadata.evidence["portability"]["status"] == "PASS"


def test_beta_rejects_non_tri_state_values_and_legacy_mapping():
    scorer = SHAREScorer(rubric=BETA_RUBRIC_VERSION)

    with pytest.raises(ValueError, match="S1 must be"):
        scorer.score({"S1": 1})
    with pytest.raises(ValueError, match="canonical signal IDs"):
        SHAREScorer(SignalMapping(), rubric=BETA_RUBRIC_VERSION)
    with pytest.raises(ValueError, match="unsupported SHARE rubric"):
        SHAREScorer(rubric="2.0.0")
    with pytest.raises(ValueError, match="unsupported SHARE rubric"):
        SHAREScorer(rubric="")
