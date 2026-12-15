# Spec 006: weekly security audit of the hosted runtimes

## Problem
The other projects audit their pinned dependencies every week; this one did not. The first audit
found three advisories in pillow 12.3.0 in the hosted dashboard runtime
(GHSA-78g4-xqwv-q3g8, CVE-2026-128066, CVE-2026-128067), fixed in 13.0.0. Streamlit 1.62.0
requires pillow<13, so the fix needs Streamlit 1.68.0 (pillow<14).

## Requirement
- `security-audit.yml` runs pip-audit on both locked runtimes on every lock change and every
  Monday, and fails on any known vulnerability.
- The dashboard lock moves to streamlit 1.68.0 and pillow 13.0.0; no other pin changes.

## Tasks
- [x] T1 Workflow with a matrix over the two locks, keeping its schedule enabled
- [x] T2 Lock, Dockerfile and lock test updated; a clean CPython 3.13 install of the new lock
      passes `pip check` and resolves to exactly the locked set
- [ ] T3 CI builds the dashboard image and checks live sessions on the new lock
