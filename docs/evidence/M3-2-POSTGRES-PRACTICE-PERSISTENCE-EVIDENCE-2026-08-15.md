# M3.2 PostgreSQL Practice Persistence — Evidence

Date: 2026-08-15

## Exact base

- Release: `v0.8.1-m3.1`
- SHA: `d4acece7121cc02cafbf95fa9a131f1c4fb763ad`

## Implementation

M3.2 adds:

- a PostgreSQL adapter implementing the M3.1 practice repository contract;
- practice-specific sessions/events tables;
- create/evidence idempotency;
- expected-version optimistic concurrency;
- row locking with `FOR UPDATE`;
- atomic event + snapshot mutation;
- canonical event SHA256;
- direct-PII rejection before database mutation;
- retention timestamps/indexes;
- Psycopg-safe statement timeout through `set_config`;
- migration/contract static validator.

## Architecture

The M2 diagnostic persistence tables are not reused or altered.

M3.2 does not apply this migration to a live database. Live application and
integration evidence are reserved for M3.3.

## Required gates

- full learning-engine pytest suite;
- curriculum contract validation;
- existing M2 PostgreSQL migration validator;
- new M3.2 migration validator;
- M1.7 Issue #23 remains OPEN;
- accepted skills/diagnostics remain 0/0;
- exact seven-file scope;
- exact PR-head CI;
- exact-SHA post-merge validation;
- exact-SHA tag and GitHub Release.
