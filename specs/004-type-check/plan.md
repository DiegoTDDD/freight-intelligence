# Plan
- `[tool.mypy]` in pyproject.toml (or mypy.ini): files, `ignore_missing_imports` for libraries without
  stubs, `check_untyped_defs`, `warn_unused_ignores`, `warn_redundant_casts`.
- `mypy==2.3.1` pinned in the dev requirements; a "Type check" step after lint.
- Fix what it finds in the code rather than silencing it: Polars statistics are narrowed through as_float and _year instead of being compared as any literal, the deploy hook keeps its parsed parameters and query string in separate names, Windows-only process flags sit behind a platform check, the route permission lookup only accepts a string path, and the dashboard launcher's messages are now in English.
