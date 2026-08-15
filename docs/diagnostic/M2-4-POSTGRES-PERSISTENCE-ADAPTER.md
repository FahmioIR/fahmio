# M2.4 — PostgreSQL Persistence Adapter + Versioned Migration

## Objective

Implement the first production-facing persistence adapter behind the M2.3
contract without provisioning or connecting to a live database yet.

The adapter targets PostgreSQL semantics and is intentionally dependency
injected through a DB-API-style connection factory. A live driver/provider is
not selected or configured in this milestone.

## What M2.4 adds

- PostgreSQL diagnostic session repository adapter;
- idempotent session creation;
- expected_version optimistic concurrency;
- row locking before evidence mutation;
- atomic append-event + snapshot update transaction;
- deterministic telemetry event hash persistence;
- versioned PostgreSQL migration;
- purge_after retention columns and indexes;
- fail-closed retention configuration;
- migration/contract validator.

## Retention policy boundary

No retention duration is invented in code or configuration.

The committed contract keeps:

retention_days = null

Live activation is prohibited until the owner chooses an explicit retention
policy. At runtime, the adapter requires a positive retention_days setting.

## Database boundary

M2.4 does not:

- provision PostgreSQL;
- choose a paid database vendor;
- store a DSN or password in Git;
- add production secrets;
- claim a live database integration test;
- enable external telemetry export.

A later milestone must provision the database, apply the migration in a safe
environment, add the actual connection driver/configuration and execute live
integration tests before production activation.

## Privacy and M1 boundary

Direct PII remains prohibited. Only opaque learner/session pseudonyms belong in
diagnostic persistence.

M1.7 Issue #23 remains OPEN and curriculum acceptance remains 0/0.

## Next

M2.5 should provision the selected PostgreSQL environment, apply the migration,
add secret-backed runtime configuration, execute live integration tests and
define the explicit retention duration before activation.
