# SHARE 2.0 Beta Support Plan

Plan version: 1.0.0
Date: 2026-07-13
Target package version: 0.2.0

## Objective

Add explicit, opt-in support for the validated-but-unadopted SHARE rubric
`2.0.0-beta.1` while preserving the existing no-argument scorer behavior as
`legacy-prototype-0.1.0`.

The beta contract is copied verbatim from the ecosystem synchronization
artifact authored from the frozen ShareScore candidate evidence. The JSON
manifest itself was not present at the recorded candidate head. It remains
non-live and non-adopted. Package, rubric, prose-specification, and
validation-suite versions remain separate metadata fields.

## Implementation

1. Vendor the exact synchronized `share-rubric-2.0.0-beta.1.json` contract in
   the package without implying it existed at the recorded candidate head.
2. Add a contract loader that verifies:
   - the semantic contract fingerprint;
   - all 25 unique canonical signal IDs;
   - five signals per SHARE bucket;
   - a fixed denominator of 25 and four points per signal;
   - the candidate remains non-adopted and non-live.
3. Extend `SHAREScorer` with an explicit `rubric` keyword:
   - omitted: preserve legacy scoring exactly;
   - `2.0.0-beta.1`: accept canonical signal IDs with `True`, `False`, or
     `None`, score only `True`, and keep the fixed denominator;
   - all other values: fail clearly.
4. Extend results additively with package/rubric/status/fingerprint metadata,
   per-signal states, and reported unscored outcomes. Preserve the legacy
   representation and dictionary shape for no-argument calls.
5. Add a changelog, version-sync checks, contract-integrity tests, score-math
   tests, explicit-opt-in tests, and outcome-exclusion tests.
6. Update only directly affected documentation and correct broken or outdated
   links encountered in those sections.

## Compatibility Decisions

- `SHAREScorer()` and `SHAREScorer(mapping=...)` retain the 0.1.0 algorithm and
  result behavior.
- The beta scorer is never selected implicitly.
- Repository adapters are out of scope; the beta accepts already measured
  canonical signal states.
- Views, downloads, citations, derivatives, and mentions are reported as
  unscored observations and never affect beta totals.
- Formal adoption and switching the default rubric are out of scope.

## Verification

- Run the complete pytest suite.
- Verify the vendored contract is byte-for-byte identical to its source.
- Run legacy examples and beta smoke checks.
- Build the source distribution and wheel when the local build frontend is
  available, then validate package metadata when possible.
- Confirm Git contains only files belonging to this task.

## Outcome

Implemented package `0.2.0` with explicit candidate opt-in and unchanged
no-argument legacy behavior. Verification completed on 2026-07-13:

- 10 pytest cases passed;
- Ruff source and test checks passed;
- the bundled contract matched the synchronization source byte-for-byte at
  SHA-256 `18a10ca798eacf502519933a08c68ab35457e301580b855471862816c47f638b`;
- the `0.2.0` wheel built and installed in isolation;
- the installed wheel included the contract and reproduced legacy and beta
  smoke scores, including outcome exclusion.
