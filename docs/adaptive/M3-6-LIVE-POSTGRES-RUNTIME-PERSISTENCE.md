# M3.6 — Live PostgreSQL Runtime Persistence Proof

M3.6 proves that the released adaptive-practice runtime can bind to the
existing PostgreSQL practice schema through secret-managed configuration,
persist synthetic practice evidence, survive a real service restart, and
reload the same state afterwards.

## Safety boundary

This milestone does not enable real learner production use.

- synthetic data only
- production eligibility remains false
- high-stakes eligibility remains false
- genuine qualified-teacher Issue #23 remains open
- accepted skills/diagnostics remain 0/0
- database credentials are never committed or printed
- the public alpha is temporarily bound to PostgreSQL only for the controlled proof
- after the proof, the public alpha is reverted to MEMORY and the database URL is removed from Render

The temporary activation/reversion is deliberate: the current public alpha is
a synthetic product preview, not an authenticated production learner surface.

## Proof sequence

1. verify exact `v0.8.6-m3.5.1` predecessor and M3.6 read-only audit
2. validate Render API authorization and Neon PostgreSQL connectivity without printing secrets
3. complete Issue -> branch -> commit -> PR -> exact-head CI -> merge
4. set the Render API service to explicit PostgreSQL runtime binding
5. deploy the exact M3.6 merge SHA
6. create one synthetic practice session through the public API
7. append exactly one synthetic evidence event
8. verify `persistence_backend=postgres`, session version 1, and one event
9. restart the real Render API service
10. reload the same session and event stream after restart
11. remove the synthetic probe rows directly from PostgreSQL
12. revert the public Render API to MEMORY
13. remove PostgreSQL secret/config variables from Render
14. redeploy the same exact merge SHA
15. verify the public runtime is back on MEMORY
16. publish sanitized evidence, exact-SHA tag, and GitHub Release

No secret value belongs in GitHub evidence, terminal summaries, or release notes.
