# M3.5 Runtime Binding + Item Resolver + Browser E2E — Evidence

Date: 2026-08-15

## Baseline

- Release: `v0.8.4-m3.4`
- Exact SHA: `a11122bd12a609a43832471f6225601900fc1edb`
- M1.7 genuine teacher Issue: #23 OPEN
- Accepted skills: 0
- Accepted diagnostics: 0

## Read-only preflight

- Audit result: PASS
- Sanitized audit SHA-256: `786BB58AEF01B6196BE630842064F402D86FBF8C2103881C6094D149063918FE`
- M3.3 local checkpoint SHA anchor: PASS
- Database connection during audit: NONE
- Secret read during audit: NONE

## M3.5 validation contract

Before merge the lifecycle must prove:

- full learning-engine pytest suite PASS
- curriculum/teacher-review contract PASS
- PostgreSQL migration contract PASS
- secret-managed binding tests PASS without a live database
- action-to-item fallback semantics PASS
- TypeScript typecheck PASS
- Next.js production build PASS with `/practice`
- Playwright browser E2E PASS in exact PR-head GitHub CI
- exact changed-file scope PASS
- M1.7 Issue #23 remains OPEN
- accepted skills/diagnostics remain 0/0

## Secret handling

No database URI, password, Neon API key, or provider-internal identifier is committed.

M3.5 does not run a new live database mutation gate. The released M3.3 live database evidence remains the infrastructure anchor.

## Eligibility

- production eligible: FALSE
- high-stakes eligible: FALSE
- synthetic runtime only: ENFORCED
- human-attestation substitution: NOT PERMITTED
