# M4.2 Evidence Contract — Groq GPT-OSS 120B Live Evaluation

- M4.1 predecessor exact-SHA lifecycle verified
- M4.2 read-only audit verified
- Terra failure classified as `insufficient_quota`, pre-merge and pre-Render
- Issue #62 / PR #63 preserved
- updated net PR scope = exact six Groq files
- full Python suite PASS
- updated exact PR-head CI PASS
- Groq API key process-local only
- `openai/gpt-oss-120b` live evaluation = 9/9 PASS
- Persian/question violations = 0/0
- answer/forbidden/boundary violations = 0/0/0
- provider errors = 0
- Render Groq secret/config mutation = NONE
- public runtime activation = FALSE
- public `/tutor` remains `provider=none`
- Issue #23 remains OPEN with acceptance 0/0/0
- exact merge-SHA tag and GitHub Release complete

- first Groq attempt: HTTP 403 / Cloudflare 1010 / 0 tokens / pre-merge / pre-Render
- recovery: explicit conventional User-Agent + JSON Accept header, regression test, then updated exact-head CI
