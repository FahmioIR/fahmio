# M2.4 PostgreSQL Persistence Adapter — Evidence

Date: 2026-08-15

## Release base

- base release: v0.7.3-m2.3
- base SHA: f94ae8c43c9e94ef908d77ff8337dfe54be240f1
- M1.7 Issue #23 remains OPEN
- accepted skills: 0
- accepted diagnostics: 0

## Implementation evidence

M2.4 adds:

- PostgreSQL repository adapter;
- create idempotency;
- evidence idempotency;
- SELECT ... FOR UPDATE concurrency protection;
- expected_version update predicate;
- append event + snapshot update in one transaction;
- rollback on conflicts/invariants;
- migration with JSONB and TIMESTAMPTZ;
- purge_after columns and indexes;
- direct-PII-free schema;
- explicit retention policy gate.

## Fail-closed production status

- live_database_provisioned=false
- production_activation_allowed=false
- retention_days=null
- external_telemetry_export_enabled=false
- live integration test still required

## Lifecycle target

Target release: v0.7.4-m2.4
