# M3.3 Neon Live Adaptive-Practice Evidence

Generated: **2026-08-15T15:33:07Z**

## Result

**PASS — released M3.2 practice persistence was migrated and validated against the live Neon target.**

## Exact release integrity

- Base release: `v0.8.2-m3.2`
- Base SHA: `60d2dd2ecdbbaf159d30d2d31e3aa3d63dc08325`
- Checkpoint SHA-256: `5CA9C6CA3528DB013AA5D3CD1DEFD3AF5D212051E7ED9772891A0D7E8F8F4E37`

## Verified live checks

- PostgreSQL major 17: PASS
- 180-day retention binding: PASS
- Practice schema: APPLIED + VALIDATED
- Create idempotency: PASS
- Evidence idempotency: PASS
- Optimistic concurrency: PASS
- Retention timestamps: PASS
- Synthetic Practice cleanup: PASS
- M2 diagnostic baseline tables present: PASS
- M2 diagnostic row counts unchanged: PASS

## Privacy and safety

- Direct PII allowed: **NO**
- External telemetry export: **DISABLED**
- Production eligibility: **FALSE**
- High-stakes eligibility: **FALSE**
- API key persisted: **NO**
- Connection URI persisted: **NO**
- Provider-internal project/branch IDs published: **NO**
- Local live checkpoint committed: **NO**

## Bounded-context verification

M3.3 exercised only the M3 adaptive-practice persistence path. The existing M2 diagnostic baseline was checked before and after the live integration run and remained unchanged.

Synthetic Practice rows created for the gate were deleted before completion.

## Acceptance boundary

This evidence is infrastructure/integration evidence only. It is not qualified-teacher review evidence and must not be counted toward M1.7 curriculum acceptance.
