# Spec 004: static type checking in CI

## Problem
CI ran lint and tests but no type checker, so a wrong argument type or an unchecked None reached
review only by reading.

## Requirement
mypy runs in CI on dashboards/, freight_intelligence/ and scripts/ with `check_untyped_defs`, and the build fails on any error.
