# Fahmio Curriculum Repository and PDF Ingestion Foundation

## Purpose

Fahmio needs a truthful, versioned curriculum repository for Iranian school education
without pretending that books or skills have been imported before they are actually verified.

The foundation separates four things:

1. **official textbook artifact** — external PDF obtained from the official textbook authority;
2. **source identity** — SHA256, book code, year, source page and provenance metadata;
3. **source structure** — verified table of contents / chapter and lesson references;
4. **Fahmio-owned learning graph** — independently authored skills, prerequisites,
   diagnostics, misconceptions and teacher review records.

The official textbook PDF itself is not copied into Git.

## Official source policy

Electronic textbook source records must point to `https://www.chap.sch.ir/`.
Candidate registration rejects another host.

A candidate source is not automatically an accepted Fahmio curriculum.
It is only a hash-locked artifact identity awaiting source/TOC verification and
the existing curriculum quality gates.

## Current truth

The repository exposes grade slots 1 through 12.

Only `IR-MATH-G8` is marked `active_existing`, because Grade 8 Mathematics is
the currently imported real curriculum corpus.

All other grades remain `structure_ready` until official books are registered,
verified and transformed into reviewed curriculum graphs.

## Repository layout

```text
data/curriculum/ir/
├── repository/
│   └── catalog.json
└── math/
    └── g8/
        ├── official-source.json
        ├── official-toc.json
        ├── graph-contract.json
        ├── skills.json
        └── ...
```

Future accepted books should follow a canonical product path such as:

```text
data/curriculum/ir/<subject-id>/g<grade>/
```

If a high-school book is track-specific, track identity must be captured in its
source metadata before a canonical path is accepted. The foundation intentionally
does not invent the complete list of official book titles or tracks.

## Registering a PDF candidate

Keep the PDF outside Git, for example:

```text
C:\Users\<user>\Downloads\Fahmio-Textbooks\<book>.pdf
```

Then run:

```powershell
python scripts/curriculum/register_official_textbook.py `
  --pdf "C:\path\to\book.pdf" `
  --source-page-url "https://www.chap.sch.ir/books/<official-id>" `
  --title-fa "عنوان رسمی کتاب" `
  --grade 8 `
  --subject-id math `
  --book-code 805 `
  --publication-year 1404 `
  --output "C:\temp\fahmio-candidate.json"
```

The command:

- verifies PDF magic bytes;
- calculates SHA256;
- requires an HTTPS `chap.sch.ir` source page;
- writes metadata only;
- never copies the PDF;
- never stores full textbook text.

The candidate JSON should be reviewed before any canonical curriculum mutation.

## PDF ingestion stages

### Gate A — artifact identity

Required:

- PDF file exists outside repository;
- SHA256;
- byte length;
- official source page;
- title;
- grade;
- subject;
- official book code;
- publication year.

### Gate B — official structure

Verify from the artifact:

- table of contents pages;
- chapters;
- lessons;
- book-specific sections;
- track/field when applicable.

Do not infer missing official structure from a language model.

### Gate C — Fahmio learning graph

Create product-owned:

- atomic skills;
- prerequisite DAG;
- misconception hypotheses;
- diagnostic items;
- mastery evidence definitions.

### Gate D — qualified review

A generated skill is not accepted solely because automation produced it.
Teacher review and source alignment remain required.

## Rights boundary

The repository stores metadata, hashes, verified structure references and
Fahmio-authored learning data. It does not redistribute textbook PDFs or the
full textbook text.

Local PDF inboxes and curriculum PDF paths are ignored by Git.
