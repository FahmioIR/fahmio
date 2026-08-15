# M2.4.1 — Psycopg Statement Timeout Hotfix

## Trigger

The first live Neon integration run for M2.5 reached the released PostgreSQL
adapter and failed before the first synthetic session insert.

Observed error:

`psycopg.errors.SyntaxError: syntax error at or near "$1"`

The released adapter parameterized PostgreSQL `SET LOCAL statement_timeout`.
With Psycopg 3 server-side binding, PostgreSQL received a `$1` placeholder in a
command position that does not accept it.

## Fix

M2.4.1 replaces both write-path timeout statements with:

`SELECT set_config('statement_timeout', %s, true)`

The bound value is explicit text such as `10000ms`.

`is_local=true` preserves transaction-local timeout behavior.

## Regression coverage

Tests verify:

- the helper emits `set_config()` rather than parameterized `SET LOCAL`;
- create-session uses the safe timeout query;
- append-evidence uses the safe timeout query;
- all previous persistence, migration, idempotency, concurrency and privacy
  tests remain green.

## Live database state

The blocked M2.5 run had already reached the released migration before the
adapter failed. M2.5 remains blocked until this hotfix is released and the live
integration gate is rerun from the exact M2.4.1 merge SHA.

## Safety boundary

- M1.7 Issue #23 remains OPEN.
- Accepted skills/diagnostics remain 0/0.
- Direct PII remains prohibited.
- External telemetry export remains disabled.
- No secrets or connection strings are committed.
