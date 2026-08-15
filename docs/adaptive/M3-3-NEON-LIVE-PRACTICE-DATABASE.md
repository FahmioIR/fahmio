# M3.3 — Neon Live Adaptive-Practice Database Gate

## Purpose

M3.3 validates the released M3.2 PostgreSQL adaptive-practice persistence adapter and migration against the verified live Neon PostgreSQL target.

This milestone publishes only sanitized infrastructure evidence. The local live checkpoint and provider credentials remain outside the repository.

## Exact released baseline

- Release: `v0.8.2-m3.2`
- Exact SHA: `60d2dd2ecdbbaf159d30d2d31e3aa3d63dc08325`
- Adapter: `m3-postgres-practice-adapter-0.1`
- Migration: `0002_m3_adaptive_practice_persistence.sql`

## Live target contract

- Provider family: Neon PostgreSQL
- Region: AWS eu-central-1
- PostgreSQL major: 17
- Application branch: `production`
- Application retention: 180 days

Provider-internal project/branch identifiers, database role, connection URI, API key, and password are intentionally omitted.

## Live validation

- Migration applied: PASS
- Schema validated: PASS
- Create idempotency: PASS
- Evidence idempotency: PASS
- Optimistic concurrency: PASS
- Retention validation: PASS
- Synthetic practice integration rows cleaned: PASS
- M2 diagnostic baseline tables present: PASS
- M2 diagnostic row counts unchanged: PASS
- Direct PII allowed: NO
- External telemetry export: DISABLED
- Production eligible: FALSE
- High-stakes eligible: FALSE

## Secret handling

- Project-scoped API key persisted: NO
- Connection URI persisted: NO
- Connection URI published: NO
- Raw live checkpoint committed: NO

## Integrity anchor

Local M3.3 checkpoint SHA-256:

`5CA9C6CA3528DB013AA5D3CD1DEFD3AF5D212051E7ED9772891A0D7E8F8F4E37`

The checkpoint remains local and is not a repository artifact.

## Acceptance boundary

M1.7 genuine qualified-teacher review remains a separate human gate. M3.3 does not accept curriculum skills or diagnostics and does not treat synthetic integration evidence as Human Attestation.

Generated from the verified live checkpoint at **2026-08-15T15:33:07Z**.
