# Spec 002: Promote ANAC's 2026-11-30 revision of 2025

## Problem
The scheduled audit of 2026-12-01 quarantined a new ANAC edition (Atualizado em: 2026-11-30). The
published air snapshot, forecasts, docs and screenshot describe the previous edition.

## Requirements
- R1 Rebuild with the unchanged prepare script; show that 2000–2024 aggregates and 2023–2024
  pairs are identical, and list what changed in 2025.
- R2 Promote: deployment/brazil_air files, provenance, forecasts recomputed.
- R3 Evidence file with both hashes, the audit report, the comparison and the decision.
- R4 Tests, generated portfolio evidence, README, brazil_air.md, project_details.md and the air
  screenshot follow the new values.

## Acceptance
- Lightweight tests pass; CI including the portfolio-evidence drift check passes.
- Selected paid-cargo models still lose to persistence: the README claim holds.
