# Reproducibility

SHARE has more than one historical definition. Reproduction therefore starts
by recording both the package version and rubric version; a score labeled only
"SHARE" is not sufficiently identified.

## Version boundaries

| Track | Package interface | Rubric status | Intended use |
| --- | --- | --- | --- |
| Legacy prototype | `SHAREScorer()` | `legacy-prototype-0.1.0` | Existing integrations and historical production comparisons |
| SHARE 2.0 beta | `SHAREScorer(rubric="2.0.0-beta.1")` | Validated candidate; not adopted; not live | Evaluation and integration testing |

The 2.0 candidate does not replace the default scorer in package `0.3.0`.

## SHARE 2.0 beta contract

Package `0.3.0` vendors the exact machine-readable contract produced for this
ecosystem synchronization at
`share/contracts/share-rubric-2.0.0-beta.1.json` and checks it every time the
rubric is first loaded. The manifest encodes the candidate frozen by the cited
evidence; the JSON file itself was not present at candidate head `f72f781`.

| Provenance field | Value |
| --- | --- |
| Manifest | `1.0.0` |
| Rubric | `2.0.0-beta.1` |
| Prose specification | `2.0.3` |
| Validation suite | `2.8.0` |
| Contract file SHA-256 | `18a10ca798eacf502519933a08c68ab35457e301580b855471862816c47f638b` |
| Semantic contract SHA-256 | `f0560741d2014d541a6a5f322985613e92b5c997d4128145f64c7b915e9438a8` |
| Evaluation signal-ID SHA-256 | `2d71498895ccafbca8bcb80122f165222f9b7baa4809a41cf0903d099a29e012` |
| Result contract | `1.0.0` |
| Result-schema SHA-256 | `15511852313787f6015fecdcc2a009353d9ce4015cb794d3b631595367a78b3e` |

Candidate source branch:
<https://github.com/ShuhanCS/sharescore/tree/codex/share2-founding-validation>

Candidate head recorded by the manifest:
<https://github.com/ShuhanCS/sharescore/commit/f72f781610a340f0e8c8ef0b1002e25b96554a72>

### Reproduce package checks

```bash
git clone https://github.com/ConductScience-Foundation/share-framework.git
cd share-framework
python -m pip install -e ".[test]"
python -m pytest -q
python examples/score_beta.py
```

The tests verify:

- the pinned file and semantic SHA-256 values;
- the exact set of 25 canonical S1-E5 IDs;
- five signals per bucket and four points per signal;
- fixed-denominator behavior for all six terminal signal states;
- boolean compatibility, explicit `null` as `not_evaluable`, and omitted
  signals as `source_missing`;
- explicit opt-in and unchanged no-argument legacy behavior;
- complete exclusion of reported outcomes from candidate score math;
- strict unknown-field, evidence-receipt, and outcome-alias validation;
- canonical result construction and tamper detection;
- package, rubric, prose, and validation version synchronization.

## Candidate evidence and its limits

The candidate manifest records these completed checks:

- Portability: `PASS` for an outcome-blind file-manifest implementation audit
  across Zenodo, Dryad, Figshare, and Harvard Dataverse.
- Full-cohort association: `PASS` for a retrospective Zenodo association,
  odds ratio `2.357` per ten points with 95% CI `[1.419, 3.915]`.
- Adoption evaluation: `NOT_RUN`; `adopted=false`.

The full-cohort result is an association. It is not causal evidence and is not
cross-repository predictive validation. The package preserves those limits in
the result metadata and does not describe the candidate as adopted or live.

Evidence receipts:

- Evaluation instrument:
  <https://github.com/ShuhanCS/sharescore/commit/4f3111552c1082b67e8efe50ea219b20f1638169>
- Portability:
  <https://github.com/ShuhanCS/sharescore/commit/bc4246ddf25121bdb2582a268546573986f2a6f4>
- Full-cohort result:
  <https://github.com/ShuhanCS/sharescore/commit/0a45f6b442c01f978fe52a3bf30236416001d8a5>
- Secondary proof:
  <https://github.com/ShuhanCS/sharescore/commit/e402d01773f24c56374fcfa0735881e462df39e1>

## Legacy production reproduction

The historical 76.4M-record results, repository pledges, and production API
belong to the legacy prototype track. They must not be used as if they were
2.0-beta results.

| Component | Complete URL |
| --- | --- |
| Scoring package | <https://github.com/ConductScience-Foundation/share-framework> |
| Repository pledges | <https://github.com/ConductScience-Foundation/share-pledges/tree/master> |
| Batch implementation | <https://github.com/ConductScience-Foundation/share-implementation/tree/master> |
| Live platform | <https://sharescore.org/> |
| Public API documentation | <https://api.sharescore.org/docs> |

Legacy step-by-step instructions:
<https://github.com/ConductScience-Foundation/share-implementation/blob/master/REPRODUCIBILITY.md>

Upstream data sources and access instructions:
<https://github.com/ConductScience-Foundation/share-implementation/blob/master/data/README.md>

Legacy validation code and outputs:
<https://github.com/ConductScience-Foundation/share-implementation/tree/master/validation>

The legacy validation directory reports the original prototype's Zenodo cohort
analyses and known-groups checks. Those findings remain historical evidence for
that rubric; they are not automatically evidence for the 2.0 candidate.

## Result provenance

Persist `VersionedSHAREResult.as_dict()` with any candidate score. It includes
result-contract, producer, manifest, rubric, prose, validation, status, and
fingerprint identity alongside record identity, all 25 terminal states,
per-signal evidence receipts, fixed score math, per-bucket state counts, and
normalized unscored outcomes. The bundled
`share/contracts/share-score-result-1.0.0.json` schema and runtime validator
fail closed on unknown fields and inconsistent score math. That record is
sufficient to identify the exact score definition even after later package or
rubric releases.
