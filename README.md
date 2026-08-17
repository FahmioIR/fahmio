# Fahmio · فهمیو

**Brand:** Fahmio · فهمیو — https://fahmio.ir
**Focus:** Persian-first adaptive learning for Iranian education  
**Initial domain:** Grade 8 Mathematics

Fahmio models what each learner knows, which misconceptions they hold, and what their next best learning action should be.

## Product thesis

The defensible layer is not an LLM wrapper. It is a structured learning system:

`Curriculum Graph → Skill Graph → Diagnostic Engine → Student Model → Adaptive Engine → AI Tutor → Teacher Intelligence`

The LLM is replaceable. The curriculum graph, mastery evidence, misconception taxonomy, pedagogical policies, and learning-outcome data are core product assets.

## M0 scope

M0 establishes:
- Product thesis
- PRD v0.1
- Architecture decisions
- Free/open-source 2026 stack
- Minimal web and learning-engine skeleton
- Curriculum source/copyright policy
- GitHub-first engineering lifecycle

## Curriculum source

The official textbook portal of Iran's Ministry of Education is treated as the canonical **reference**:

`http://www.chap.sch.ir/`

Textbook PDFs/full text are **not** mirrored in this repository. Product-owned curriculum structures, questions, hints, misconception labels, and explanations are created independently unless explicit reuse permission is obtained.

See:
- `docs/research/CHAP-SCH-IR-ASSESSMENT.md`
- `docs/architecture/ADR-0002-curriculum-source-and-rights.md`

## Repository layout

- `apps/web` — student/teacher web experience
- `services/learning-engine` — diagnostic/mastery/adaptive engine
- `packages/learning-contracts` — shared typed learning contracts
- `docs/product` — product thesis and PRD
- `docs/architecture` — ADRs
- `docs/curriculum` — product-owned skill graph plans
- `docs/research` — source and technology assessments
- `docs/roadmap` — milestone lifecycle

## Development

The project is intentionally **free/open-source-first** for local development. Production infrastructure may still have hosting, GPU, SMS/email, storage, or operational costs.

### Web
- Node.js 24 LTS
- Next.js 16.2.x LTS
- React 19.2.x
- TypeScript
- Tailwind CSS 4.3
- Better Auth
- pnpm + Turborepo

### Learning/AI
- Python 3.14
- FastAPI
- uv
- PostgreSQL 18
- pgvector
- Valkey
- open-weight model gateway
- Qwen3 Embedding family
- PaddleOCR PP-OCRv5 Persian track when OCR enters scope

## Engineering lifecycle

Every meaningful milestone follows:

**Issue → branch → commit → PR → checks/evidence → merge → exact-SHA tag → GitHub Release**

No local-only milestone is considered complete.
