# Spec: 009-pyarrow-brotli

## Problem
The dashboard lock pins pyarrow 25.0.1, whose wheels bundle a Brotli decoder affected by CVE-2026-111497.

## Requirements
- Move pyarrow to 26.0.1 in the dashboard lock. No other pin changes.

## Acceptance
- The lock resolves and CI, including the dashboard image check, stays green.
