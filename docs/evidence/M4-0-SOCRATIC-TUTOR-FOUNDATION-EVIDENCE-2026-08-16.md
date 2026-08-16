# M4.0 Evidence Contract — Socratic Tutor Foundation

Required evidence:

- exact M3.6 predecessor tag/release SHA verified
- M4.0 read-only audit SHA verified
- Issue #23 remains OPEN
- accepted skills = 0
- accepted diagnostics = 0
- review records = 0
- deterministic Socratic policy tests PASS
- non-synthetic request rejection PASS
- answer_revealed remains FALSE
- production/high-stakes eligibility remains FALSE
- llm_provider remains `none`
- web typecheck/build PASS
- browser E2E PASS
- exact PR-head CI PASS
- exact changed-file scope PASS
- exact merge SHA deployed to API and Web
- public `/tutor` HTTP 200
- public `POST /v1/socratic-tutor/respond` contract PASS
- public exact-origin CORS PASS
- exact merge-SHA tag and GitHub Release complete

M4.0 does not read or configure any LLM secret and does not make an external model call.
