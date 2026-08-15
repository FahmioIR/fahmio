# M2.5 - Neon Live Database Gate

## Purpose

M2.5 validates the released PostgreSQL diagnostic persistence contract against a real Neon PostgreSQL database without changing the product's human-acceptance policy.

## Released adapter baseline

- Base release: `v0.7.5-m2.4.1`
- Base SHA: `c57af83d135b74627645c2c9b26fcdafcbb9e4cd`
- M2.4.1 corrected Psycopg `statement_timeout` handling through transaction-local `set_config`.

## Live target

- Provider family: Neon PostgreSQL
- Region: AWS eu-central-1
- PostgreSQL major: 17
- Application branch: `production`
- Database contract: PostgreSQL
- Application retention: 180 days

Provider-internal project and branch identifiers are deliberately omitted from public evidence because they are not needed to verify the engineering gate.

## Live validation contract

The M2.5 live gate verifies:

1. the released M2.4 schema exists and matches the expected column contract;
2. required retention and sequence indexes exist;
3. session creation is idempotent;
4. evidence append/update is idempotent;
5. stale `expected_version` writes are rejected;
6. `purge_after` aligns to the 180-day application retention policy;
7. synthetic integration rows are removed before completion.

## Privacy and secret policy

- Direct PII is not allowed.
- External telemetry export is disabled.
- The Neon API key remains project-scoped.
- The API key is never persisted by the gate.
- The connection URI is retrieved in memory and is never printed or persisted.
- Public GitHub evidence contains no database password, API key, or connection URI.
- The local live checkpoint is not committed.

## Product acceptance boundary

M2.5 proves infrastructure and persistence behavior only.

It does not create teacher acceptance evidence, does not accept any skill or diagnostic, and does not override the M1 human-review gate.
