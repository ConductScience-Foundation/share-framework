# Changelog

All notable package changes are documented here. Package releases use Semantic
Versioning; rubric, prose-specification, and validation-suite versions remain
independent provenance fields.

## 0.3.0 - 2026-07-14

### Added

- Add canonical per-record score-result contract `1.0.0`, bundled JSON Schema,
  schema fingerprint verification, and runtime result validation.
- Add six explicit terminal signal states: `present`, `absent`, `unsupported`,
  `not_evaluable`, `source_missing`, and `failed`.
- Add strict structured signal decisions and normalized per-signal evidence
  receipts.
- Add a versioned input envelope for record identity, signal decisions, and
  report-only outcomes.

### Changed

- Make candidate results emit the canonical result document with producer,
  rubric, scoring, bucket, signal, evidence, and outcome sections.
- Normalize canonical outcome names and documented count aliases while keeping
  every outcome outside score math.
- Reject unknown top-level and nested fields, invalid states, malformed
  receipts, invalid counts, and conflicting outcome aliases.
- Preserve the rubric contract at `2.0.0-beta.1`; only the package and result
  contract versions move in this release.

## 0.2.0 - 2026-07-13

### Added

- Additive, explicit `SHAREScorer(rubric="2.0.0-beta.1")` support for the
  validated candidate rubric.
- Exact bundled rubric contract with byte-level and semantic fingerprint
  verification.
- Canonical S1-E5 tri-state scoring at four points per supported signal with a
  fixed denominator of 25.
- Rich result metadata covering package, manifest, rubric, prose, validation,
  status, evidence, and fingerprints.
- Unscored reporting of views, downloads, citations, derivatives, and mentions.

### Compatibility

- Preserve `SHAREScorer()` and `SHAREScorer(mapping=...)` behavior from 0.1.0,
  now explicitly labeled `legacy-prototype-0.1.0`.
- Keep `2.0.0-beta.1` opt-in, non-adopted, and non-live.

## 0.1.0 - 2026-02-10

- Initial legacy prototype scorer, repository mapping interface, and S-Index.
