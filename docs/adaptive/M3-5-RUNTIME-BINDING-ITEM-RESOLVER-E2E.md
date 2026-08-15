# M3.5 — PostgreSQL Runtime Binding, Item Resolver, and Browser E2E

## Goal

Connect the M3.4 adaptive-practice product slice to the released M3.2 PostgreSQL repository through an explicit secret-managed runtime binding, expose an auditable action-to-item resolver, and verify the Persian `/practice` journey in a real browser.

## Exact baseline

- Base release: `v0.8.4-m3.4`
- Base SHA: `a11122bd12a609a43832471f6225601900fc1edb`
- M3.2 PostgreSQL adapter: `m3-postgres-practice-adapter-0.1`
- M3.4 runtime: `m3-practice-runtime-0.1`

## Runtime binding

M3.5 adds an explicit repository binding:

- `ALT_M35_PRACTICE_REPOSITORY=memory` is the default and performs no database access.
- `ALT_M35_PRACTICE_REPOSITORY=postgres` requires:
  - `ALT_M35_PRACTICE_DATABASE_URL`
  - `ALT_M35_PRACTICE_RETENTION_DAYS`
- `ALT_M35_PRACTICE_STATEMENT_TIMEOUT_MS` is optional and defaults to 10000 ms.

The database URI is consumed from process environment only. It is never committed, printed, copied to evidence, or included in binding repr/error messages. Selecting PostgreSQL constructs the released repository lazily; no connection is attempted until repository work is requested.

The PostgreSQL driver is pinned to `psycopg[binary]==3.3.4`, matching the already successful M3.3 live integration gate.

## Action-to-item resolver

The released curriculum currently has:

- 98 diagnostic items
- 98 skills with diagnostics
- exactly 1 diagnostic item per skill
- no difficulty field suitable for harder-item ranking
- no authored hint field

M3.5 therefore does not invent nonexistent variants.

Resolver behavior:

- `PREREQUISITE_REMEDIATION`: resolve the diagnostic attached to the prerequisite target skill.
- `SPACED_REVIEW`: resolve the target-skill diagnostic.
- `HINT`: keep the current item and explicitly report that no authored hint exists.
- `PARALLEL_ITEM`: choose a distinct item when available; otherwise return the same item with an explicit one-item fallback reason.
- `HARDER_ITEM`: choose a higher-difficulty item only when future catalog metadata supports it; otherwise use an explicit fallback and never claim a synthetic item is harder.

Every resolution reports candidate count, whether a distinct variant exists, resolution mode, and fallback reason.

## Browser E2E

Playwright exercises the real M3.5 `/practice` page with the real FastAPI service.

CI runs Chromium with in-memory practice persistence. No database secret is required by browser CI.

## Safety boundary

M3.5 remains DEVELOPMENT-ONLY and SYNTHETIC-ONLY.

- production eligible: false
- high-stakes eligible: false
- direct PII prohibited
- M1.7 Issue #23 remains the genuine qualified-teacher acceptance gate
- automated evidence does not substitute for Human Attestation
