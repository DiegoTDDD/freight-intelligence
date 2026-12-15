# Plan
- `[tool.coverage.*]` in pyproject.toml: source is the repository, tests, scripts and UI entry points
  omitted; `fail_under` set from the first measured CI run.
- `pytest --cov --cov-report=term` in the test step, pytest-cov 7.1.0 pinned.
- `.pre-commit-config.yaml`: pre-commit-hooks v6.0.0 (yaml, toml, merge conflicts, large files),
  ruff-pre-commit v0.17.6, gitleaks v8.30.1. Verified with `pre-commit run --all-files`.
