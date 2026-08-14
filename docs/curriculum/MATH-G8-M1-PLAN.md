# M1 Plan — Grade 8 Mathematics Skill Graph

## Goal

Produce the first product-owned, versioned skill/prerequisite graph for Grade 8 Mathematics.

## Source alignment

Official book portal:
`http://www.chap.sch.ir/`

The official textbook is used for alignment/reference only. No textbook binary/full text is committed.

## Skill ID convention

`IR-MATH-G8-{DOMAIN}-{NNN}`

Example:
- `IR-MATH-G8-NUM-001`
- `IR-MATH-G8-ALG-001`

## Skill record

Each skill will include:

```json
{
  "id": "IR-MATH-G8-ALG-001",
  "title_fa": "نمونه مهارت",
  "description_fa": "توضیح محصولی مستقل",
  "prerequisite_ids": [],
  "mastery_evidence": [],
  "misconception_ids": [],
  "difficulty_band": "FOUNDATION",
  "source_alignment": {
    "authority": "chap.sch.ir",
    "book_code": null,
    "school_year": null,
    "chapter_reference": null
  }
}
```

## M1 deliverables

- official Grade 8 Mathematics source record/version
- chapter-level map
- 80–150 atomic skill candidates
- prerequisite DAG validation
- misconception taxonomy v0.1
- independently authored diagnostic items for the first skill cluster
- schema validation
- teacher review protocol
- GitHub release

## Quality bar

A skill is not accepted merely because an LLM generated it. It must have:
- clear observable evidence;
- meaningful granularity;
- prerequisite logic;
- assessment feasibility;
- teacher-readable Persian wording.
