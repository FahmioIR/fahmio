# ADR-0001 — Free/Open 2026 Technology Baseline

**Status:** Accepted for M0  
**Date:** 2026-08-14

## Decision

Use a free/open-source-first stack with no mandatory paid AI API for local development.

## Web

- Node.js 24 LTS
- Next.js 16.2.11 Active LTS baseline
- React 19.2.x
- TypeScript
- Tailwind CSS 4.3
- Better Auth (MIT)
- pnpm 10
- Turborepo

Why not Next.js 16.3 preview:
M0 prefers the current security-maintained LTS line over preview features.

## Learning engine

- Python 3.14
- FastAPI 0.139.x
- uv
- Pydantic
- pytest / Hypothesis

## Data

- PostgreSQL 18
- pgvector 0.8.6
- Valkey 9.1.1

PostgreSQL remains the source of truth. Vector search is an extension, not a separate canonical datastore.

## AI

Provider-neutral interface.

Local/open-weight path:
- Qwen3 family for multilingual reasoning experiments
- Qwen3-Embedding-0.6B for low-cost multilingual embeddings
- Qwen3 reranker track if retrieval evaluation justifies it
- vLLM for later GPU serving
- Ollama/llama.cpp-class local runners for development where useful

No model is permanently hardwired into the domain layer.

## OCR

When handwriting/document ingestion enters scope:
- PaddleOCR PP-OCRv5 multilingual model track for Persian (`fa`)
- Evaluate PP-OCRv6 only when Persian support is explicitly available and benchmarked.

## Observability

- OpenTelemetry
- Prometheus
- Grafana

## Testing

- Vitest / TypeScript checks
- Playwright for browser journeys
- pytest / Hypothesis for learning algorithms
- contract tests between web and learning engine

## Security/supply chain

- Dependabot
- lockfiles
- minimal GitHub Actions permissions
- SBOM/signing track before production release
- secret scanning locally/CI using free tooling

## Source references checked 2026-08-14

- Next.js: https://nextjs.org/blog
- React: https://react.dev/versions
- Node: https://nodejs.org/en/about/previous-releases
- Python: https://www.python.org/downloads/
- FastAPI: https://fastapi.tiangolo.com/release-notes/
- uv: https://docs.astral.sh/uv/
- PostgreSQL: https://www.postgresql.org/
- pgvector: https://github.com/pgvector/pgvector
- Valkey: https://valkey.io/download/
- Qwen3 Embedding: https://github.com/QwenLM/Qwen3-Embedding
- PaddleOCR: https://www.paddleocr.ai/
- Better Auth: https://github.com/better-auth/better-auth

## Cost caveat

The software stack can be free/open-source, but production hosting, GPU inference, storage, email/SMS, monitoring retention, backups, and network traffic can create real costs. The architecture avoids *mandatory vendor fees*; it does not claim zero production operating cost.
