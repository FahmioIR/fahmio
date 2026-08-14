# ADR-0002 — Official Curriculum Source and Rights Boundary

**Status:** Accepted for M0  
**Date:** 2026-08-14

## Context

The official Iranian textbook portal is:

`http://www.chap.sch.ir/`

The portal identifies itself as the official publication source for electronic textbook files and warns against unauthorized online/offline publication and distribution. Individual textbook pages also state that rights are reserved.

## Decision

Use `chap.sch.ir` as a **canonical reference source**, not as content to mirror.

### Allowed in this repository
- official source URL
- book code/year metadata
- our own chapter/skill identifiers
- our own skill graph
- our own prerequisite graph
- our own misconception taxonomy
- our own assessment items
- our own explanations/hints
- citations/traceability metadata

### Not allowed without explicit permission
- textbook PDF copies
- textbook image copies
- full textbook text
- bulk republished excerpts
- derivative redistribution that requires authorization

## Ingestion policy

No unattended bulk scraper is approved in M0.

A future ingestion pipeline must have:
1. documented permission/legal basis;
2. rate/robots/terms review;
3. provenance fields;
4. content hashing;
5. source version/year;
6. takedown/update process.

## Product design implication

The curriculum graph is product-owned. The official book is evidence/reference for alignment, not the runtime database itself.

## Permission track

Create a later business/legal milestone for formal permission/licensing if direct textbook content materially improves the product.
