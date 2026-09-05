# Grade 1 official-source verification runner

This runner verifies the exact official Grade 1 C101, C103 and C104 PDF identities from the registered `chap.sch.ir` URLs without committing or redistributing textbook PDFs.

It performs only artifact-identity checks:

- official host is `chap.sch.ir` / `www.chap.sch.ir`;
- transport is normalized to HTTPS;
- PDF magic bytes are valid;
- SHA-256 matches the batch registry;
- byte length matches the batch registry;
- PDF page count matches the batch registry.

The downloaded PDF exists only in the ephemeral GitHub Actions workspace. The only uploaded artifact is a metadata-only JSON verification report. Full textbook text, page images and PDF binaries are not stored as workflow artifacts.

A successful run closes the current source-availability blocker for automated engineering work, but it does **not** verify official lesson/section boundaries and does not authorize learning-graph activation. Structure verification and qualified-human review remain separate fail-closed gates.
