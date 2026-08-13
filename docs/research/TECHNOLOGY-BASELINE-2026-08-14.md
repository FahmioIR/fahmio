# Technology Baseline — 2026-08-14

This document freezes the M0 research baseline. Versions are intentionally conservative where preview releases exist.

| Area | M0 baseline | Reason |
|---|---|---|
| Node | 24 LTS | production LTS |
| Next.js | 16.2.11 LTS | current security-maintained LTS |
| React | 19.2.x | current stable family |
| Tailwind | 4.3 | current stable family |
| Python | 3.14.x | current stable feature series |
| FastAPI | 0.139.x | current stable line checked in July 2026 |
| uv | 0.12.0 | current stable Python project/package workflow |
| pnpm | 10.34.5 | exact workspace package-manager baseline for M0 |
| PostgreSQL | 18 | current production major |
| pgvector | 0.8.6 | current checked changelog release |
| Valkey | 9.1.1 | open-source cache/data-structure server |
| Better Auth | 1.6.x | stable self-hosted TypeScript auth line |
| Embedding | Qwen3-Embedding-0.6B | Apache-2.0, multilingual |
| OCR/Persian | PaddleOCR PP-OCRv5 multilingual | explicit Persian support |

## Why not blindly choose every newest preview?

"2026 technology" means using current, security-supported technology. Preview/canary features are evaluated separately and promoted only when they improve the product with acceptable risk.
