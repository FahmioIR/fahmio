# M5.3 Authenticated Persisted Runtime Binding Evidence

Date: 2026-08-16

## Predecessor

- M5.2 exact merge: 2e6ebf61ec436cafcb47b49621752c6ff5d2cda2
- M5.2 exact tree: c0c0bb4c5792b86a9f1c4e2bed3f1d499c2d3c1e
- M5.2 exact tag: v0.10.2-m5.2
- M5.3 v2 preflight SHA256: 2E04077AAF38036B306432A29933924CBBF9A5FC7BF0CD809BE81CC4457BA605

## Corrected v2 interpretation

The v2 preflight reported:

`BLOCKED_M5_3_RUNTIME_BINDING_CONTRACT_INCOMPLETE`

That decision is not treated as a missing runtime repository.

The same proof established all required reuse facts:

- practice repository constructor exists
- `PracticeRuntimeBinding` factory exists
- `PracticeRuntimeBinding` exposes `repository`
- `main.py` uses the binding

M5.3 therefore reuses the existing binding and does not duplicate database environment resolution.

## Implementation

- existing M5.1 Teacher Intelligence API gains `persisted-snapshot` route
- existing `PracticeRuntimeBinding.repository` is injected from `main.py`
- M5.2 session-owned adapter performs persisted ownership verification
- existing HMAC learner allowlist is enforced before persistence access

## Validation target

- M5.2 baseline: 212 passed
- M5.3 targeted persisted API tests: 12 passed
- M5.3 full learning-engine regression: 224 passed
- exact five-file tracked-source scope
- exact PR-head checks:
  - learning-engine
  - web
  - browser-e2e

## Safety

- feature remains default-disabled
- no new DB env variable
- no direct learner SQL lookup
- no learner-session enumeration
- no schema migration
- no provider/LLM calls
- no Render mutation
- Issue #23 remains OPEN
- accepted skills/diagnostics/review records remain 0/0/0
- production/high-stakes eligibility remains false
