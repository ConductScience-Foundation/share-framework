# Canonical SHARE 2.0 Result Contract Plan

Plan version: 1.0.0
Date: 2026-07-14
Target package version: 0.3.0
Rubric contract: 2.0.0-beta.1 (unchanged)

## Objective

Define and enforce one versioned per-record result contract for the SHARE 2.0
candidate scorer. The contract must preserve fixed-denominator scoring while
making evidence, outcome reporting, input rejection, and every terminal signal
state explicit.

## Contract decisions

1. Score-result contract version `1.0.0` is independent of the rubric and
   package versions.
2. Canonical terminal signal states are `present`, `absent`, `unsupported`,
   `not_evaluable`, `source_missing`, and `failed`.
3. Only `present` earns four points. Every other terminal state earns zero;
   the denominator remains 25.
4. Boolean inputs remain compatible: `true` maps to `present` and `false` maps
   to `absent`. Explicit `null` maps to `not_evaluable`; an omitted canonical
   signal maps to `source_missing`. Other states must be named explicitly.
5. A signal may be supplied as a structured decision containing `state` and
   evidence receipts. Receipts are copied into the canonical result and use a
   strict, versioned shape.
6. The five canonical outcome fields and documented count aliases are accepted,
   normalized, and reported but never scored. Conflicting aliases fail closed.
7. Unknown top-level fields, unknown signal decision fields, unknown evidence
   receipt fields, invalid outcome values, and invalid terminal states fail
   closed.
8. The canonical result exposes rubric identity, producer identity, fixed score
   math, per-bucket state counts, all 25 signal decisions, evidence receipts,
   and normalized unscored outcomes.

## Implementation

- Add the canonical JSON result schema as a bundled package contract.
- Add shared result-building and validation logic in `share/result_contract.py`.
- Make `VersionedSHAREResult.as_dict()` emit the canonical contract while
  preserving direct score properties and the legacy scorer path.
- Add a checked-in cross-repository golden fixture and parity-focused tests.
- Bump package SemVer from `0.2.0` to `0.3.0` and update documentation and the
  changelog without modifying the rubric manifest.

## Verification

- Complete package test suite.
- Contract and rubric byte hashes remain pinned.
- Golden result fixture validates and is emitted exactly apart from the
  explicitly versioned producer identity.
- Unknown-field, alias-conflict, evidence, and terminal-state tests fail closed.
- Existing legacy scorer behavior remains unchanged.

## Outcome

Implemented package `0.3.0` with result contract `1.0.0` while preserving rubric
`2.0.0-beta.1` byte-for-byte. Verification completed on 2026-07-14:

- 20 pytest cases passed;
- Ruff checks and formatting checks passed for all task-touched Python files;
- the JSON Schema passed Draft 2020-12 schema validation and validated a live
  scorer result;
- the cross-repository fixture produced normalized semantic-result SHA-256
  `1827c90ed51c03e592cbc62c291742d05f096af87e22e7a449e82fc9efdbf9db`;
- the `0.3.0` wheel built successfully, contained both bundled contract files,
  installed in isolation, and reproduced candidate scoring;
- the rubric manifest remained at SHA-256
  `18a10ca798eacf502519933a08c68ab35457e301580b855471862816c47f638b`.
