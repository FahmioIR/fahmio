# M1.5 Online Teacher Review Portal — Phase A Evidence

Base release: `v0.4.0-m1.4`
Base SHA: `64ad7322134a4730d1bca1d3fa6e0f9295249cef`
Target release after visual acceptance: `v0.5.0-m1.5`

Phase A scope:

- Persian `/teacher/review` UI;
- server-side access-code gate;
- eight-hour bearer teacher session;
- reviewer identity and qualification-evidence reference;
- Chapter 1 20-skill + 20-diagnostic review batch;
- autosaved SQLite draft;
- accept / revise / reject decisions;
- rationale plus seven-item checklist;
- explicit human attestation;
- submitted M1.4-compatible review record;
- no direct curriculum acceptance mutation;
- safe synthetic temporary Cloudflare Quick Tunnel preview;
- backend regression tests and existing CI.

Phase A intentionally stops with the Pull Request open after CI and temporary
online visual preview. Merge, exact-SHA tag and GitHub Release are deferred
until visual acceptance of the teacher portal.
