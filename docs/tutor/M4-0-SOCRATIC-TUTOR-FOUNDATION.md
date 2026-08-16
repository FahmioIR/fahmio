# M4.0 — Socratic Tutor Foundation

M4.0 introduces the first product-visible Socratic tutoring slice on top of the released M3 adaptive-practice runtime.

## Product behavior

The tutor does not provide an answer key. It chooses a deterministic Persian coaching move from learner evidence:

- restate the goal
- explain the first step
- challenge a suspected misconception
- escalate structured hints
- ask for self-check reasoning
- ask a transfer question after strong evidence

The public alpha route is `/tutor` and the API route is `POST /v1/socratic-tutor/respond`.

## M4.0 boundary

This is the policy and product foundation, not the final generative tutor.

- LLM provider: NONE
- external model call: NONE
- synthetic requests only
- answer-key revelation: FALSE
- production eligible: FALSE
- high-stakes eligible: FALSE
- genuine teacher acceptance Issue #23 remains OPEN
- accepted skills/diagnostics remain 0/0

A later M4 milestone may add a provider adapter behind the same safety contract after deterministic policy, evaluation, and injection boundaries are proven.

## Release gate

M4.0 requires local Python tests, web typecheck/build, browser E2E, exact PR-head CI, exact merge-SHA deployment to both existing Render services, public `/tutor` health, public API response validation, exact-origin CORS, exact-SHA tag, and GitHub Release.
