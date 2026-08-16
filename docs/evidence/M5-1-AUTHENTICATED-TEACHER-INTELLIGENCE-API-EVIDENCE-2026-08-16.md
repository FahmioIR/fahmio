# M5.1 Authenticated Teacher Intelligence API Evidence

Date: 2026-08-16

## Predecessor

- M5.0 exact merge: b808437356ef3e6eaf6f352be4b24a711a1fa9d4
- M5.0 exact tree: ab56529e6120fe021163e04c6b6a68eb5178949d
- M5.0 exact tag: v0.10.0-m5.0
- M5.1 preflight SHA256: 13B0797E43DA9C80BA86F16E210156D9687B48B1CFEC20B42504F0DEBFEAC2AD
- M5.1 decision: PASS_READY_FOR_M5_1_AUTHENTICATED_TEACHER_INTELLIGENCE_API_IMPLEMENTATION

## Implementation scope

M5.1 adds:

- dedicated HMAC teacher capability token
- signed learner allowlist
- default-disabled authenticated Teacher Intelligence API
- fail-closed secret configuration
- route registration in the learning-engine FastAPI app
- regression tests

M5.1 intentionally does not add:

- persisted learner lookup
- classroom roster
- tenant/school model
- production teacher login
- provider/LLM calls
- Render configuration
- domain changes

## Validation target

- M5.0 baseline: 188 passed
- M5.1 targeted API tests: 12 passed
- M5.1 full learning-engine regression: 200 passed
- exact five-file tracked-source scope
- exact PR-head GitHub checks:
  - learning-engine
  - web
  - browser-e2e

## Safety

- default endpoint state is disabled
- missing auth configuration fails closed
- learner scope is signed
- secret/token are never echoed in successful responses
- production/high-stakes eligibility stays false
- Issue #23 remains OPEN
- accepted skills/diagnostics/review records remain 0/0/0
