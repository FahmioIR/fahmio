# AI Learning Twin — Agent Contract

## Product invariant

Do not turn AI Learning Twin into a generic chatbot.

Every learning feature must connect to one or more of:
- skill
- prerequisite
- evidence
- misconception
- mastery
- next learning action
- teacher intervention

## Curriculum invariant

- `chap.sch.ir` is an official curriculum reference.
- Do not commit Ministry textbook PDFs or full copyrighted textbook text.
- Do not silently scrape or mirror copyrighted content.
- Store source metadata/URLs, product-owned skill mappings, and independently authored content.
- Any direct copyrighted-content reuse requires explicit permission evidence.

## AI invariant

- LLM output is not source of truth.
- Model providers must be replaceable.
- Prefer structured outputs validated against schemas.
- Record model/version/prompt-policy metadata for educational decisions.
- Do not expose hidden chain-of-thought.
- Student reasoning may be collected only when explicitly provided by the student.

## Minor safety/privacy invariant

- Minimize personal data.
- Do not require sensitive data for core learning.
- Keep auditability for automated educational recommendations.
- Avoid persuasive/companion behaviors targeting children.
- Teacher/guardian visibility policies are product requirements, not optional extras.

## GitHub lifecycle

Every milestone:
Issue → branch → commits → PR → checks/evidence → merge → exact-SHA tag → release.
