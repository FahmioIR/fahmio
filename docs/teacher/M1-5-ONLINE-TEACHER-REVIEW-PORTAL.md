# M1.5 — Online Qualified Teacher Review Portal

M1.5 turns the M1.4 review contract into a usable Persian teacher workflow.

## Real portal mode

The full-stack route is:

`/teacher/review`

The web application talks to the learning engine through
`NEXT_PUBLIC_LEARNING_ENGINE_URL`.

The server requires `ALT_TEACHER_REVIEW_ACCESS_CODE` before it will create a
teacher session. Reviewer role is fixed server-side to
`grade_8_mathematics_teacher`.

The portal records reviewer identity and a qualification-evidence reference,
loads the Chapter 1 batch, autosaves all 20 skill and 20 diagnostic decisions,
requires rationale/checklists, and requires explicit human attestation.

## Safety boundary

Online submission creates a review record in SQLite. It does **not** mutate
`skills.json`, diagnostics, teacher-review manifest, or accepted counts.

A submitted record must still pass the M1.4 acceptance workflow and the normal
GitHub lifecycle before curriculum acceptance changes.

## Temporary online preview

The current GitHub plan does not provide Pages for this private repository.
Visual/UX acceptance therefore uses a temporary Cloudflare Quick Tunnel to a
local preview server.

Preview mode uses synthetic demo content and disables submission. It contains
no real teacher credentials, real qualification evidence, or real curriculum
answer-key dataset. The temporary public tunnel must be stopped after testing.

Cloudflare Quick Tunnel is a development/test transport only; it is not the
production hosting architecture for the teacher portal.

## Local full-stack test

Set a local access code before starting the API:

`$env:ALT_TEACHER_REVIEW_ACCESS_CODE = "<local-secret>"`

Start the learning engine and Next.js web app using the existing local runtime
workflow, then open:

`http://127.0.0.1:3000/teacher/review`

Do not commit the access code or any teacher credential/document.
