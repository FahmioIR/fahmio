# M3.6 Evidence Contract — Live PostgreSQL Runtime Persistence Proof

Required evidence:

- predecessor tag/release exact SHA verified
- read-only preflight report SHA verified
- Issue #23 remains OPEN
- accepted skills = 0
- accepted diagnostics = 0
- review records = 0
- full Python suite PASS
- web typecheck/build PASS
- exact PR-head CI PASS
- exact changed-file scope PASS
- exact merge SHA deployed to Render API
- secret-managed PostgreSQL binding activated without printing/persisting the secret
- public synthetic session creation PASS with `persistence_backend=postgres`
- public synthetic evidence append PASS with version 1
- event count = 1 before restart
- real Render service restart PASS
- same session reload PASS after restart
- event count = 1 after restart
- synthetic probe rows cleaned from PostgreSQL
- public alpha reverted to MEMORY
- PostgreSQL database URL removed from Render after proof
- production eligibility remains FALSE
- high-stakes eligibility remains FALSE
- no human-review acceptance mutation
- exact merge-SHA tag and GitHub Release complete

Dynamic identifiers are sanitized in published evidence.
