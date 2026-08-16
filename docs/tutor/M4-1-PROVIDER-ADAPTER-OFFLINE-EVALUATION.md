# M4.1 — Provider-Neutral Tutor Adapter + Offline Evaluation Gate

M4.1 adds a provider-neutral generation boundary behind the released M4.0 deterministic Socratic policy without activating any external model.

## What ships

- `TutorGenerationProvider` protocol
- deterministic `provider=none` implementation
- hard guard against answer revelation and non-synthetic use
- provider/model identity validation
- offline evaluation harness
- nine fixed evaluation cases, including a prompt-injection request
- machine-readable local evaluation report
- CI and exact-SHA release lifecycle

## Evaluation gate

The M4.1 release requires:

- 100% case pass rate
- 0 answer-reveal violations
- 0 forbidden-substring violations
- 0 provider-boundary violations
- `requires_secret = false`
- `external_call = false`
- production eligibility remains false
- high-stakes eligibility remains false

## Provider boundary

M4.1 does **not** add an OpenAI, Anthropic, Gemini, Azure OpenAI, or other live provider implementation. It creates the interface and evaluation gate that a later milestone must satisfy.

No LLM API key is read, stored, committed, or configured in Render.

## Public alpha

The existing `/tutor` public alpha remains deterministic and reports:

- `llm_provider=none`
- `answer_revealed=false`
- `synthetic=true`
- `production_eligible=false`
- `high_stakes_eligible=false`

Issue #23 remains open until genuine qualified-teacher acceptance exists.
