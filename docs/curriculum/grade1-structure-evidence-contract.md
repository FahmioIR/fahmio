# Grade 1 structure evidence contract

This contract governs automated structure-evidence extraction for the exact official Grade 1 artifacts C101, C103, and C104.

The runner may download the exact registry URL only after enforcing the `chap.sch.ir` allowlist. Before any structure evidence is emitted, SHA-256, byte length, and PDF page count must match the registry exactly.

The extractor may process PDF text transiently in runner memory only to identify short table-of-contents labels and candidate page boundaries. It must not persist or upload textbook bodies, page images, or full-page text.

The only uploaded artifact is metadata-only JSON containing short candidate section labels, printed page references, evidence PDF pages, candidate physical PDF page starts/ends, provenance, and confidence metadata.

All output remains `pending_manual_structure_review`. Automated extraction cannot create or approve `official-structure.json`, cannot authorize graph or assessment construction, cannot claim qualified-human review, and cannot activate runtime curriculum surfaces.

A later reviewed change must reconcile the candidate evidence against the exact source and explicitly update each subject's fail-closed structure gate before downstream curriculum artifacts are permitted.
