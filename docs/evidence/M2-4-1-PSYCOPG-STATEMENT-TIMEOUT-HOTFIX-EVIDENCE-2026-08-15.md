# M2.4.1 Psycopg Statement Timeout Hotfix — Evidence

Date: 2026-08-15

## Base

- base release: v0.7.4-m2.4
- base SHA: c61aa5fcb5cb8b848286cd6bd505e35cd28cd28b

## Live failure evidence

The first M2.5 Neon live gate:

- verified the exact Neon project and PostgreSQL 17 target;
- retrieved the connection URI in memory;
- reached the released PostgreSQL adapter;
- failed when the timeout command was server-bound as `$1`.

No API key or connection URI was printed or committed.

## Corrective evidence

The hotfix uses PostgreSQL `set_config()` with a bound text duration and
transaction-local scope. Regression tests cover both adapter write paths.

## Safety

- M1.7 Issue #23: OPEN
- accepted skills: 0
- accepted diagnostics: 0
- teacher review records: 0
- direct PII: prohibited
- external telemetry export: disabled

Target release: v0.7.5-m2.4.1
