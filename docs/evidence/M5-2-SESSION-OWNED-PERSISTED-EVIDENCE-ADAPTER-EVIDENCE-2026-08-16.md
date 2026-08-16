# M5.2 Session-Owned Persisted Evidence Adapter Evidence

Date: 2026-08-16

## Predecessor

- M5.1 exact merge: 36c2863156d2698f5b1a89b6df8724a4ff9680c4
- M5.1 exact tree: 286d875e45b54088383550e5f121e64fa9b338a8
- M5.1 exact tag: v0.10.1-m5.1
- M5.2 v3 preflight SHA256: 75E20F8DFE47A3B3E147CD93E50127C0B09D8704BF9BB8EE6CDEF0AF4B409068
- M5.2 v3 decision: PASS_READY_FOR_M5_2_EXPLICIT_LEARNER_SCOPED_READER_ADAPTER_DESIGN

## Corrected persistence contract

The v3 proof rejected the earlier claim that an existing direct learner-scoped SQL reader was already available.

The accepted contract is:

- persisted owner field exists
- session-scoped reader exists
- persisted event reader exists
- direct owner SQL predicate is absent

## Implementation

M5.2 adds a standalone adapter that:

- verifies persisted session ownership using learner_pseudonym
- fails closed before event reads on scope mismatch
- reuses existing load_session and list_events
- maps persisted practice event data into M5.0 Teacher Intelligence evidence
- aggregates multiple verified sessions deterministically

## Validation target

- M5.1 baseline: 200 passed
- M5.2 targeted adapter tests: 12 passed
- M5.2 full learning-engine regression: 212 passed
- exact four-file tracked-source scope
- exact PR-head checks:
  - learning-engine
  - web
  - browser-e2e

## Safety and deployment boundary

- no endpoint registration
- no schema migration
- no direct learner SQL lookup introduced
- no provider/LLM calls
- no Render mutation
- Issue #23 remains OPEN
- accepted skills/diagnostics/review records remain 0/0/0
- production/high-stakes eligibility remains false
