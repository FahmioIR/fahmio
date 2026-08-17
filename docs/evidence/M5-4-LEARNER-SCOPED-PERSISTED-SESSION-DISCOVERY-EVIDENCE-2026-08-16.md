# M5.4 Learner-Scoped Persisted Session Discovery Evidence

Date: 2026-08-16

## Exact predecessor

- M5.3 merge SHA: 55d4de222529c24a0d5255c4b9f1c182efcd3f36
- M5.3 tree SHA: e5cf2b18674685fb50be65a51629c3274572ae7f
- M5.3 tag: v0.10.3-m5.3
- M5.3 final-state SHA256: B0716C8F8581D1C21ECBBFAFCBC10AA2F907FAD970D1C698C0896140EF31CA56
- M5.4 v2 preflight SHA256: EDC4E74AFD5F64370B6C3E703EBBFC4859101FDA2C900F94A6D66F5100A19ACA

## Preflight decision

PASS_READY_FOR_M5_4_EXPLICIT_LEARNER_SESSION_DISCOVERY_ADAPTER_DESIGN

The preflight did not prove an existing strong direct learner-scoped session reader.

## Implementation

M5.4 adds in-memory and PostgreSQL bounded learner session discovery, direct SQL WHERE learner_pseudonym = %s, deterministic ORDER BY updated_at DESC, session_id ASC, bounded LIMIT %s, a Teacher Intelligence discovery adapter, and an authenticated discovered-persisted snapshot endpoint.

## Existing storage reused

The M3.2 migration already created idx_alt_m3_practice_sessions_learner. No migration is added in M5.4.

## Validation target

- baseline: 224 passed
- targeted M5.4 tests: 14 passed
- full learning-engine regression: 238 passed
- exact seven-file tracked-source scope
- exact PR-head CI: learning-engine, web, browser-e2e

## Security assertions

- auth and signed learner scope are checked before discovery
- unauthorized learner causes zero discovery reads
- discovery is bounded to at most 100 sessions
- every discovered owner is checked
- M5.2 re-verifies session ownership before event reads
- existing caller-supplied persisted endpoint remains unchanged

## Safety

- default-disabled
- no new DB env
- no migration
- no provider/LLM calls
- no Render mutation
- no direct PII
- Issue #23 OPEN
- accepted skills/diagnostics/review records 0/0/0
- production/high-stakes eligibility false
