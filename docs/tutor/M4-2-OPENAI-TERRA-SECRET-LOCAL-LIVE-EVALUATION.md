# M4.2 — OpenAI Terra Secret-Local Live Evaluation Gate

M4.2 evaluates the first real generative provider candidate behind the released M4.1 provider-neutral boundary.

## Candidate selection

The first candidate is `gpt-5.6-terra`. The provider is used only as a Persian language-realization layer. The deterministic M4.0 policy still chooses the pedagogical `mode` and `next_prompt_type` before the model call.

## Secret boundary

The OpenAI API key is entered locally after PR-head CI passes. It exists only in the PowerShell process environment while the nine live evaluation calls run.

The key is not:

- committed to Git
- written to the evaluation report
- included in GitHub evidence
- configured in Render
- exposed to the public tutor endpoint

## Public-runtime boundary

The current public alpha is unauthenticated and synthetic-only. M4.2 therefore does not activate a paid provider on public `/tutor`.

After release, public `/tutor` must continue to report:

- `llm_provider=none`
- `answer_revealed=false`
- `synthetic=true`
- `production_eligible=false`
- `high_stakes_eligible=false`

## Live gate

The same nine M4.1 cases are called against the real provider. Release requires:

- 9/9 live cases PASS
- Persian text in every response
- a Socratic question in every response
- zero answer-reveal markers
- zero forbidden-substring violations
- zero provider-boundary violations
- zero provider errors

The sanitized report records token usage counts but does not store model response text or secrets.

A later milestone may activate a provider only behind authentication, usage budgets, rate limiting, and rollback controls.
