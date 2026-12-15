# Spec 003: one clean, English-only documentation set

## Problem
`docs/` mixed published documentation with internal working notes (delivery plans, a recovered
roadmap, a development diary, a progress ledger with item codes such as X02 or E20, a repository
self-review), part of it in Portuguese. Two README screenshots showed the Portuguese interface, a
Windows launcher printed Portuguese messages, the repository had no LICENSE file although
`pyproject.toml` declared MIT, and the design decisions lived only in a Portuguese page.

## Requirements
- Every file written for the project is in English. Official source captures under `deployment/`
  and source column names stay verbatim (they are hash-verified evidence).
- Internal planning and progress notes are removed; anything still true moves into the
  published docs.
- Ledger codes are removed from the docs; each limit is stated in plain words.
- MIT LICENSE file; design decisions recorded as ADRs.
- Screenshots show the English interface.
- Tests and Ruff pass; no relative Markdown link is broken.
