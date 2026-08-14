# ADR-0003 — Learning Core Boundaries

**Status:** Accepted for M0

## Decision

Separate three layers.

### 1. Deterministic domain layer
Owns:
- skills
- prerequisites
- item keys
- evidence
- mastery updates
- policy constraints

### 2. Statistical learning layer
Owns:
- BKT/IRT-style estimation
- uncertainty
- item calibration
- diagnostic item selection
- spaced review

### 3. Generative AI layer
Owns:
- hint language
- explanation variants
- natural-language classification assistance
- teacher summaries

Generative AI cannot directly mutate mastery without validated structured evidence.

## Reason

This prevents hallucinated educational state, improves testability, enables model replacement, and creates a defensible learning engine.
