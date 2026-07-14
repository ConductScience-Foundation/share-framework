from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from share import (
    BETA_RUBRIC_VERSION,
    RESULT_CONTRACT_VERSION,
    SHAREScorer,
    ScoreResultContractError,
    TERMINAL_STATES,
    validate_canonical_result,
)
from share.result_contract import (
    RESULT_CONTRACT_FILE_SHA256,
    RESULT_CONTRACT_FILENAME,
)
from share.rubrics import load_beta_rubric


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "canonical_score_result_case.json"
FIXTURE_SHA256 = "cf5493109c1f80060b49e74fb90404b478468a689df04c00c32120a75d94917b"


def _fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _score(payload: dict) -> dict:
    return SHAREScorer(rubric=BETA_RUBRIC_VERSION).score(payload).as_dict()


def test_cross_repo_fixture_emits_the_canonical_result_semantics():
    fixture = _fixture()
    assert hashlib.sha256(FIXTURE_PATH.read_bytes()).hexdigest() == FIXTURE_SHA256

    result = _score(fixture["input"])

    assert result["result_contract"]["version"] == RESULT_CONTRACT_VERSION
    assert result["producer"] == {"name": "share-framework", "version": "0.3.0"}
    assert result["record"] == {
        "id": "10.1234/example.dataset",
        "repository_id": "example-repository",
    }
    assert result["scoring"]["share_score"] == fixture["expected"]["share_score"]
    assert result["scoring"]["state_counts"] == fixture["expected"]["state_counts"]
    assert result["reported_unscored"] == fixture["expected"]["reported_unscored"]
    semantic_result = deepcopy(result)
    semantic_result["producer"] = {"name": "<producer>", "version": "0.3.0"}
    semantic_payload = json.dumps(
        semantic_result, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    assert (
        hashlib.sha256(semantic_payload).hexdigest()
        == fixture["expected"]["semantic_result_sha256"]
    )
    validate_canonical_result(result, manifest=load_beta_rubric().manifest)


def test_schema_and_result_contract_identity_are_pinned():
    path = ROOT / "share" / "contracts" / RESULT_CONTRACT_FILENAME
    assert hashlib.sha256(path.read_bytes()).hexdigest() == RESULT_CONTRACT_FILE_SHA256

    result = _score({})
    assert result["result_contract"] == {
        "name": "share-score-result",
        "version": "1.0.0",
        "schema_sha256": RESULT_CONTRACT_FILE_SHA256,
    }
    assert result["rubric"]["version"] == "2.0.0-beta.1"


def test_all_terminal_states_are_distinct_and_only_present_scores():
    result = _score(_fixture()["input"])
    by_id = {signal["id"]: signal for signal in result["signals"]}

    assert tuple(result["scoring"]["state_counts"]) == TERMINAL_STATES
    assert by_id["S1"]["state"] == "present"
    assert by_id["S1"]["points"] == 4
    assert by_id["S2"]["state"] == "absent"
    assert by_id["S3"]["state"] == "unsupported"
    assert by_id["S4"]["state"] == "not_evaluable"
    assert by_id["S5"]["state"] == "source_missing"
    assert by_id["H1"]["state"] == "failed"
    assert all(
        signal["points"] == (4 if signal["state"] == "present" else 0)
        for signal in result["signals"]
    )


def test_evidence_receipts_are_normalized_and_preserved():
    result = _score(_fixture()["input"])
    by_id = {signal["id"]: signal for signal in result["signals"]}

    receipt = by_id["S1"]["evidence"][0]
    assert receipt == {
        "kind": "source_field",
        "source": "https://example.org/api/records/123",
        "locator": "$.metadata.spatial",
        "observed_at": "2026-07-14T12:00:00Z",
        "sha256": "a" * 64,
        "note": "Structured geographic coverage was supplied by the depositor.",
    }
    assert by_id["H1"]["evidence"][0]["kind"] == "error"


@pytest.mark.parametrize(
    "payload",
    [
        {"bogus": True},
        {1: True},
        {"signals": {"S1": {"state": "present", "extra": True}}},
        {
            "signals": {
                "S1": {
                    "state": "present",
                    "evidence": [
                        {
                            "kind": "source_field",
                            "source": "source",
                            "extra": True,
                        }
                    ],
                }
            }
        },
    ],
)
def test_unknown_fields_fail_closed(payload):
    with pytest.raises(ScoreResultContractError, match="unknown field"):
        _score(payload)


def test_outcomes_are_canonicalized_excluded_and_alias_conflicts_fail():
    result = _score({"S1": True, "view_count": 10, "citation_count": 2})
    assert result["scoring"]["share_score"] == 4.0
    assert result["reported_unscored"] == {
        "views": 10,
        "downloads": None,
        "citations": 2,
        "derivatives": None,
        "mentions": None,
    }

    with pytest.raises(ScoreResultContractError, match="conflicting aliases"):
        _score({"views": 1, "view_count": 2})
    with pytest.raises(ScoreResultContractError, match="non-negative integer"):
        _score({"views": True})


def test_validator_rejects_score_tampering_and_as_dict_is_detached():
    scored = SHAREScorer(rubric=BETA_RUBRIC_VERSION).score({"S1": True})
    first = scored.as_dict()
    moved = deepcopy(first)
    moved["scoring"]["share_score"] = 100.0

    with pytest.raises(ScoreResultContractError, match="share_score"):
        validate_canonical_result(moved, manifest=load_beta_rubric().manifest)

    unknown = deepcopy(first)
    unknown["extra"] = True
    with pytest.raises(ScoreResultContractError, match="unknown field"):
        validate_canonical_result(unknown, manifest=load_beta_rubric().manifest)

    first["signals"][0]["state"] = "failed"
    assert scored.as_dict()["signals"][0]["state"] == "present"
