"""Example: score measured signals with the SHARE 2.0 beta candidate."""

from share import BETA_RUBRIC_VERSION, SHAREScorer


record = {
    "record_id": "10.1234/example",
    "repository_id": "example-repository",
    "signals": {
        "S1": {
            "state": "present",
            "evidence": [
                {
                    "kind": "source_field",
                    "source": "https://example.org/api/records/123",
                    "locator": "$.metadata.spatial",
                }
            ],
        },
        "S2": False,
        "S3": "unsupported",
        "H1": True,
        "A1": True,
        "R1": True,
        "E1": True,
    },
    # Outcomes are retained for reporting but never change the beta score.
    "reported_unscored": {"downloads": 12_000, "citations": 18},
}

scorer = SHAREScorer(rubric=BETA_RUBRIC_VERSION)
result = scorer.score(record)

print(result)
print(f"SHARE score: {result.total}/100")
print(f"Rubric: {result.rubric_version} ({result.rubric_status})")
print(f"Semantic fingerprint: {result.rubric_fingerprint}")
print(f"Reported, unscored outcomes: {result.reported_unscored}")
print(f"Result contract: {result.as_dict()['result_contract']}")
