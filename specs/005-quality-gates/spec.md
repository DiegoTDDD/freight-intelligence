# Spec 005: the same quality gates as every other project

## Requirement
- The test job measures line and branch coverage of the library code and fails below a floor
  set just under the measured value, so coverage cannot silently drop.
- A pre-commit configuration runs locally what CI runs on style (Ruff), basic file checks and
  gitleaks secret scanning.
