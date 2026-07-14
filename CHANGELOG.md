# Changelog

All notable package changes are documented here. Package releases use Semantic
Versioning; rubric, prose-specification, and validation-suite versions remain
independent provenance fields.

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
