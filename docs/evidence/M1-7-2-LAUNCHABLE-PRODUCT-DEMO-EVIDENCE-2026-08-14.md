# M1.7.2 — Launchable Product Demo Evidence

Date: 2026-08-14

## Base

- Base release: `v0.6.1-m1.7.1`
- Exact base SHA is verified by the implementation script before mutation.
- M1.7.1 already released the expandable teacher-review UX and Chapter 1
  synthetic demo.

## Change scope

- `/launch/` product showcase page
- dedicated responsive CSS module
- product/deployment documentation
- evidence document

## Required checks

- backend regression tests
- M1.4 curriculum contract validation
- web typecheck
- normal Next.js build
- static export build
- `/launch/` HTML markers
- teacher synthetic demo HTML marker
- repository clean after generated-file cleanup
- accepted skills = 0
- accepted diagnostics = 0
- review records = 0
- exact PR-head CI success

## Deployment boundary

Phase A deploys only the static export to Vercel. The Vercel upload directory is
outside the repository and contains no teacher-review SQLite database, access
code, reviewer identity, qualification evidence, or repository secrets.

The Phase A deployment is for visual acceptance. Merge, exact-SHA tag
`v0.6.2-m1.7.2`, GitHub Release, and Issue closure remain blocked until visual
acceptance is explicitly confirmed.
