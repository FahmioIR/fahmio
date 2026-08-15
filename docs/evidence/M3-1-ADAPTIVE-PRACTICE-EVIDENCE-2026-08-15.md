# M3.1 Adaptive Practice Evidence + Persistence — Evidence

Date: 2026-08-15

## Exact base

- Release: `v0.8.0-m3.0`
- SHA: `085e6de9114ce57b58a9a0afc2c5b957291273eb`

## Scope

- versioned M3 practice persistence contract;
- practice session snapshot;
- privacy-safe practice evidence event;
- deterministic evidence-to-next-action transition;
- create and evidence idempotency;
- optimistic concurrency;
- event/snapshot sequence invariant;
- reference in-memory repository for contract tests;
- no reuse of M2 diagnostic database tables.

## Required gates

- full learning-engine pytest suite;
- curriculum contract validator;
- M3.0 policy markers preserved;
- M2 production persistence markers preserved;
- M1.7 Issue #23 remains OPEN;
- acceptance remains 0/0;
- exact five-file change scope;
- exact PR-head GitHub CI;
- exact-SHA post-merge validation;
- exact-SHA tag and GitHub Release.

## Safety

M3.1 remains development-only until genuine qualified-teacher acceptance.
No synthetic review is applied to curriculum acceptance.
