# SHARE Framework

An open Python implementation of SHARE, a 0-100 measure of scientific data
sharing quality.

Package `0.3.0` has two deliberately separate scoring paths:

- `SHAREScorer()` preserves the 0.1.0 prototype exactly and reports rubric
  `legacy-prototype-0.1.0`.
- `SHAREScorer(rubric="2.0.0-beta.1")` explicitly selects the validated SHARE
  2.0 candidate. It is not adopted and is not the live scoring model.

Package, rubric, prose-specification, and validation-suite versions are
reported separately so a score can be reproduced without guessing which
definition produced it.

## SHARE 2.0 beta

The candidate has five deposit-time buckets, each containing five signals:

| Bucket | Name | Candidate signals | Maximum |
| --- | --- | --- | ---: |
| S | Stewardship | Geographic context, temporal context, contributor roles, subject classification, ethical transparency | 20 |
| H | Harmonization | Methods, contributor PID, organization PID, references, description quality | 20 |
| A | Access | Access status, license clarity, license permissiveness, no embargo, format openness | 20 |
| R | Reusability | Documentation artifact, analysis code, package manifest, transparent packaging, meaningful filenames | 20 |
| E | Engagement | Related publication, related data/software, funding, version tracking, community standards | 20 |

Each canonical signal from `S1` through `E5` ends in exactly one state:
`present`, `absent`, `unsupported`, `not_evaluable`, `source_missing`, or
`failed`. Only `present` earns four points. Every other state earns zero; the
denominator always remains 25 and is never reweighted.

Boolean inputs remain concise aliases: `True` means `present`, `False` means
`absent`, explicit `None` means `not_evaluable`, and an omitted signal means
`source_missing`. Named terminal states and structured decisions are available
when an adapter needs to preserve a more exact reason and evidence receipts.

| State | Meaning | Points |
| --- | --- | ---: |
| `present` | The source evidence satisfies the signal decision. | 4 |
| `absent` | The signal is evaluable and the evidence does not satisfy it. | 0 |
| `unsupported` | The repository adapter cannot measure this signal. | 0 |
| `not_evaluable` | The adapter supports the signal, but this record cannot be evaluated. | 0 |
| `source_missing` | Required source evidence is missing from the record or snapshot. | 0 |
| `failed` | Evaluation was attempted but did not complete successfully. | 0 |

Views, downloads, citations, derivatives, and mentions may be supplied for
reporting, but they never affect a 2.0 beta score. In particular, the `R` bucket
now measures deposit-time reusability rather than accumulated popularity.

| Canonical outcome | Accepted input names |
| --- | --- |
| `views` | `views`, `view_count` |
| `downloads` | `downloads`, `download_count` |
| `citations` | `citations`, `citation_count` |
| `derivatives` | `derivatives`, `derivative_count`, `derived_count` |
| `mentions` | `mentions`, `mention_count` |

Aliases normalize to the canonical name. Supplying aliases for the same
outcome with different values is an error.

### Install from source

```bash
git clone https://github.com/ConductScience-Foundation/share-framework.git
cd share-framework
python -m pip install -e ".[test]"
```

Repository: <https://github.com/ConductScience-Foundation/share-framework>

### Score with the candidate

```python
from share import BETA_RUBRIC_VERSION, SHAREScorer

record = {
    "record_id": "10.1234/example",
    "repository_id": "example-repository",
    "signals": {
        "S1": {
            "state": "present",
            "evidence": [{
                "kind": "source_field",
                "source": "https://example.org/api/records/123",
                "locator": "$.metadata.spatial",
            }],
        },
        "S2": False,
        "S3": "unsupported",
        "H1": True,
        "A1": True,
        "R1": True,
        "E1": True,
    },
    "reported_unscored": {"downloads": 12_000},
}

scorer = SHAREScorer(rubric=BETA_RUBRIC_VERSION)
result = scorer.score(record)
document = result.as_dict()

print(result.total)                    # 20.0
print(result.rubric_version)           # 2.0.0-beta.1
print(result.rubric_status)            # validated_candidate
print(result.reported_unscored)        # outcomes retained for reporting
print(result.rubric_fingerprint)       # semantic contract SHA-256
print(document["result_contract"])     # canonical result schema identity
```

The scorer also accepts the historical flat signal mapping. Canonical outcome
fields and documented count aliases are normalized and never scored. Unknown
top-level fields, unknown nested fields, conflicting aliases, malformed
evidence receipts, and invalid terminal states fail closed.

The result contract is bundled at
`share/contracts/share-score-result-1.0.0.json`. Every result includes all 25
terminal states, per-signal evidence, fixed score math, per-bucket state counts,
rubric fingerprints, producer identity, record identity, and normalized
unscored outcomes.

An evidence receipt requires `kind` and `source`; it may also carry `locator`,
`observed_at`, `sha256`, and `note`. Canonical results emit all six receipt
fields, using `null` for omitted optional values, and reject additional fields.
Allowed kinds are `source_field`, `source_file`, `api_response`, `detector`,
`policy`, `error`, and `other`.

Run the complete example with:

```bash
python examples/score_beta.py
```

## Legacy compatibility path

The default remains the original 0.1.0 prototype so existing callers do not
silently receive different scores:

```python
from share import SHAREScorer

scorer = SHAREScorer()
result = scorer.score({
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
})

print(result)
# SHAREResult(S=16, H=16, A=20, R=8.2, E=16, total=76.2)
print(result.rubric_version)
# legacy-prototype-0.1.0
```

`SignalMapping` also remains available for existing repository-specific legacy
adapters. It is intentionally rejected by the 2.0 beta scorer, which accepts
already measured canonical signal states.

## S-Index

The S-Index is computed from a collection of SHARE results:

> A researcher has an S-Index of *k* when they have *k* datasets, each with a
> SHARE score of at least *k*.

```python
results = scorer.score_batch(records)
s_index = scorer.compute_s_index(results)
```

## Contract provenance

The package contains the exact machine-readable contract produced for this
ecosystem synchronization at
`share/contracts/share-rubric-2.0.0-beta.1.json`. It encodes the candidate
frozen by the ShareScore evidence; the JSON manifest itself was not present at
the candidate head. Loading it verifies the file, semantic contract, signal-ID
set, scoring math, and non-adoption status before a record can be scored.

- Package version: `0.3.0`
- Result contract: `1.0.0`
- Result-schema SHA-256: `15511852313787f6015fecdcc2a009353d9ce4015cb794d3b631595367a78b3e`
- Rubric version: `2.0.0-beta.1`
- Prose specification: `2.0.3`
- Validation suite: `2.8.0`
- Semantic contract SHA-256: `f0560741d2014d541a6a5f322985613e92b5c997d4128145f64c7b915e9438a8`
- Signal-ID SHA-256: `2d71498895ccafbca8bcb80122f165222f9b7baa4809a41cf0903d099a29e012`

Frozen candidate evidence branch:
<https://github.com/ShuhanCS/sharescore/tree/codex/share2-founding-validation>

Candidate head recorded by the manifest:
<https://github.com/ShuhanCS/sharescore/commit/f72f781610a340f0e8c8ef0b1002e25b96554a72>

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for evidence scope and exact
reproduction paths.

## Contributing

Please open issues and pull requests at
<https://github.com/ConductScience-Foundation/share-framework>.

Changes to an adopted rubric require a new rubric version. Package changes use
Semantic Versioning independently of the rubric version.

## Citation

```text
He S, He YH, Corscadden L. SHARE Framework: A Universal Metric for
Scientific Data Sharing Quality. ConductScience Foundation, 2026.
```

## License

Apache License 2.0. See [LICENSE](LICENSE).

## Team

- Shuhan He, MD — Scientific Steward
- Yijian Henry He, PhD — Technical Steward
- Louise Corscadden, PhD — Community Steward

ConductScience Foundation: <https://conductscience.org/foundation>
