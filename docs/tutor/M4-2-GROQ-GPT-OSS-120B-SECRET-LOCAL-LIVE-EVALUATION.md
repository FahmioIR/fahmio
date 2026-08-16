# M4.2 — Groq GPT-OSS 120B Secret-Local Live Evaluation Gate

M4.2 preserves Issue #62 and PR #63 while pivoting the real-provider candidate from OpenAI Terra to Groq `openai/gpt-oss-120b` after the Terra calls reached the API but were rejected with `insufficient_quota` before token generation.

The M4.0 deterministic policy still owns `mode` and `next_prompt_type`. Groq only realizes a short Persian Socratic message.

The adapter uses Chat Completions, strict JSON Schema output, low reasoning effort, hidden reasoning, bounded completion tokens, and ten-second spacing between the nine live cases.

`GROQ_API_KEY` is entered locally after updated PR-head CI. It exists only in process memory, is never committed or evidenced, and is never configured in Render.

Public `/tutor` remains `provider=none`. M4.2 does not activate a live provider on the unauthenticated public alpha.

Release requires 9/9 live cases, Persian and Socratic-question compliance, zero answer/forbidden/boundary violations, and zero provider errors.

## HTTP client compatibility recovery

The first Groq live attempt was rejected before inference with HTTP 403 / Cloudflare error 1010. The standard-library client now sends an explicit conventional User-Agent and `Accept: application/json`. No API key, model output, or Render configuration is changed by this compatibility fix.

## HTTP client compatibility recovery

The first Groq live attempt was rejected before inference with HTTP 403 / Cloudflare error 1010. The standard-library client now sends an explicit conventional User-Agent and `Accept: application/json`. No API key, model output, or Render configuration is changed by this compatibility fix.
