# Grade 1 official-source verification runner

This runner verifies the exact official Grade 1 C101, C103 and C104 PDF identities from the registered `chap.sch.ir` URLs without committing or redistributing textbook PDFs.

It performs only artifact-identity checks:

- official host is `chap.sch.ir` / `www.chap.sch.ir`;
- the exact transport registered in the batch is preserved;
- HTTPS is used when the registered source is HTTPS;
- legacy registered HTTP URLs are permitted only as `registry_http_hash_pinned` transport and are accepted solely when the downloaded bytes match the already registered SHA-256, byte length and PDF page count;
- redirects are rejected if they leave the official host allowlist;
- PDF magic bytes are valid;
- SHA-256 matches the batch registry;
- byte length matches the batch registry;
- PDF page count matches the batch registry.

The existing Grade 1 batch contains exact hash-locked `http://chap.sch.ir/...` source URLs. The official endpoint currently cannot be assumed to provide a certificate valid for the bare `chap.sch.ir` hostname, so the verifier must not silently rewrite those exact registered URLs to HTTPS. Integrity is fail-closed on the pre-registered SHA-256 plus size and page-count checks.

The downloaded PDF exists only in the ephemeral GitHub Actions workspace and is removed after verification. The only uploaded artifact is a metadata-only JSON verification report. Full textbook text, page images and PDF binaries are not stored as workflow artifacts.

The verifier always emits the metadata-only report, including transport/download errors, so failures remain auditable without retaining textbook content.

A successful run closes the current source-availability blocker for automated engineering work, but it does **not** verify official lesson/section boundaries and does not authorize learning-graph activation. Structure verification and qualified-human review remain separate fail-closed gates.
