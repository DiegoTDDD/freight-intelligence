# 0006. Keep official source captures verbatim

Status: accepted

## Context
Several Brazilian figures come from official dashboards (ANTT Power BI, ANTAQ Aquarela) with no
download API. Their page text and spreadsheets are in Portuguese and can be revised by the source.

## Decision
The captures under `deployment/` are stored exactly as retrieved, with their SHA-256 in the
provenance files, and the loaders reconcile the parsed tables against them (row counts, totals and
independent margins). Revision audits compare a fresh download with the stored copy and never
promote a change automatically.

## Consequences
These raw files stay in Portuguese, the source's language; everything written for this project is
in English. A source revision becomes a reviewed commit with its evidence kept in `docs/evidence/`.
