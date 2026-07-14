"""Example: score measured signals with the SHARE 2.0 beta candidate."""

from share import BETA_RUBRIC_VERSION, SHAREScorer


signals = {
    # Canonical signal states are True, False, or None (not evaluable).
    **{f"{bucket}{index}": None for bucket in "SHARE" for index in range(1, 6)},
    "S1": True,
    "H1": True,
    "A1": True,
    "R1": True,
    "E1": True,
    # Outcomes are retained for reporting but never change the beta score.
    "downloads": 12_000,
    "citations": 18,
}

scorer = SHAREScorer(rubric=BETA_RUBRIC_VERSION)
result = scorer.score(signals)

print(result)
print(f"SHARE score: {result.total}/100")
print(f"Rubric: {result.rubric_version} ({result.rubric_status})")
print(f"Semantic fingerprint: {result.rubric_fingerprint}")
print(f"Reported, unscored outcomes: {result.reported_unscored}")
