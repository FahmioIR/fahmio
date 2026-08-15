# M3.2 — PostgreSQL Adaptive-Practice Persistence Adapter + Migration

## Objective

Implement a PostgreSQL adapter behind the released M3.1
`PracticeEvidenceRepository` contract, while keeping adaptive-practice data
isolated from the M2 diagnostic tables.

## Adds

- `PostgresPracticeEvidenceRepository`;
- create-session idempotency;
- evidence idempotency with canonical event SHA256;
- `SELECT ... FOR UPDATE` optimistic concurrency;
- atomic event append + snapshot update;
- PostgreSQL migration `0002_m3_adaptive_practice_persistence.sql`;
- JSONB practice state/evidence columns;
- TIMESTAMPTZ review/retention timestamps;
- `purge_after` retention indexes;
- direct-PII fail-closed event validation;
- migration/contract validator.

## Statement timeout

The adapter uses:

`SELECT set_config('statement_timeout', %s, true)`

with a value such as `10000ms`.

It intentionally does not use `SET LOCAL statement_timeout = %s`, avoiding
the Psycopg parameterization failure fixed previously in M2.4.1.

## Bounded-context isolation

M3.2 creates:

- `alt_m3_practice_sessions`
- `alt_m3_practice_events`

It does not alter or reuse:

- `alt_m2_diagnostic_sessions`
- `alt_m2_diagnostic_events`

## Retention

No retention duration is invented in this release. The committed contract
keeps `retention_days=null`, while the runtime adapter requires an explicit
positive value.

M3.3 must bind the already-approved live retention policy before applying
this migration to the live Neon environment.

## Safety

- M1.7 Issue #23 remains OPEN.
- Accepted skills/diagnostics remain 0/0.
- No Human Attestation is fabricated.
- `production_eligible=false`.
- `high_stakes_eligible=false`.
- Direct PII is prohibited.
- External telemetry export remains disabled.
- No database URL, password, or provider secret is committed.

## Release target

`v0.8.2-m3.2`

## Next

M3.3 — apply the migration to the existing Neon environment and execute an
isolated live adaptive-practice create/evidence/idempotency/concurrency/
cleanup integration gate.
