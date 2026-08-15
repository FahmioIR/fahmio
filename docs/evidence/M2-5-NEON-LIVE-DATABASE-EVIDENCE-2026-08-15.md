# M2.5 - Neon Live Database Evidence

Generated: **1405-05-24T12:35:37Z**

## Integrity anchors

- Base release: `v0.7.5-m2.4.1`
- Exact base SHA: `c57af83d135b74627645c2c9b26fcdafcbb9e4cd`
- Local live checkpoint SHA-256: `28E9FC946989675747E8CCD5F36E51649BA514EA354B791FCE19EAE5052D0806`
- Local checkpoint file committed to GitHub: **NO**

## Sanitized live target

- Provider: Neon PostgreSQL
- Region: AWS eu-central-1
- PostgreSQL major: **17**
- Branch: `production`
- Application retention: **180 days**

## Live gate results

- [x] Project-scoped API key validated against the intended Neon project.
- [x] Exact project region and PostgreSQL major validated.
- [x] Connection URI retrieved only in memory.
- [x] Released M2.4 schema applied or already present.
- [x] Live schema column contract validated.
- [x] Required retention/sequence indexes validated.
- [x] Session create idempotency passed.
- [x] Evidence append idempotency passed.
- [x] Optimistic concurrency conflict enforcement passed.
- [x] 180-day retention calculation passed.
- [x] Synthetic live integration data cleanup passed.
- [x] Direct PII remains disabled.
- [x] External telemetry export remains disabled.
- [x] API key persistence: **NO**.
- [x] Connection URI persistence: **NO**.

`migration_applied_now` was **false** on the exact M2.4.1 rerun, which confirms the released schema was already present and was validated rather than blindly reapplied.

## Sanitization statement

This evidence intentionally omits:

- Neon project ID;
- Neon branch ID;
- API key material;
- PostgreSQL connection URI;
- database password or credentials;
- synthetic learner/session/event identifiers.

The local checkpoint is retained outside the repository and is represented publicly only by its SHA-256 integrity anchor.

## Acceptance state

- Accepted skills: **0**
- Accepted diagnostics: **0**
- Qualified teacher review records: **0**
- M2 mode remains **DEVELOPMENT-ONLY** until genuine teacher acceptance.
- M1.7 acceptance state is not mutated by M2.5.

## GitHub lifecycle

- Issue: #40
- Branch: `agent/m2-5-neon-live-evidence-v1`
- Target tag: `v0.7.6-m2.5`
- GitHub Actions is the validation gate before merge.
