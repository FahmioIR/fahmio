# M3.4 Adaptive Practice Product Integration — Evidence

Date: 2026-08-15

## Exact base

- Release: `v0.8.3-m3.3`
- SHA: `30173f51f8965e20fc8bad348c6420edfa0901a6`

## Product integration

M3.4 adds:

- development-only adaptive-practice session API;
- synthetic-only practice session creation;
- evidence append with expected-version conflict handling;
- event inspection for development/audit;
- Persian-first `/practice` web route;
- M2 diagnostic/mastery → M3 evidence bridge;
- next-action presentation;
- prerequisite-target follow-up session flow.

## Safety invariants

- M1.7 Issue #23 remains OPEN.
- Accepted skills remain 0.
- Accepted diagnostics remain 0.
- Qualified teacher review records remain 0.
- Synthetic evidence is not Human Attestation.
- Production eligibility remains false.
- High-stakes eligibility remains false.
- Direct PII is not accepted by M3.4 practice identifiers.
- No database credential, Neon URI, API key, or provider secret is committed.
- M2 diagnostic persistence tables are not reused by M3 practice evidence.

## Required validation

- full learning-engine pytest suite;
- curriculum contract validation;
- M3 PostgreSQL migration contract validation;
- TypeScript workspace typecheck;
- Next.js production build including `/practice`;
- exact changed-file allowlist;
- exact PR-head GitHub CI;
- exact-SHA post-merge validation;
- exact-SHA tag and GitHub Release.
