# Spec: 008-pillow-advisory

## Problem
The weekly security audit fails on CVE-2026-137940 (pillow 13.0.0, ImageMath divide/modulo crash). No fixed release exists and the code does not use ImageMath.

## Requirements
- Ignore only CVE-2026-137940 in security-audit.yml, with a comment saying when to remove it.
- No other pin changes.

## Acceptance
- pip-audit passes on both locks and still fails on any other advisory.
