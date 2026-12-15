# Architecture decision records

| ADR | Decision |
| --- | --- |
| [0001](0001-keep-us-and-brazil-series-separate.md) | Keep the US FAF series and each Brazilian source as separate series |
| [0002](0002-choose-models-on-validation-only.md) | Choose forecasting baselines on validation only and report the reserved test as it comes out |
| [0003](0003-hosted-app-reads-hash-checked-snapshots.md) | The hosted app reads small hash-checked snapshots and never runs the pipeline |
| [0004](0004-deploy-only-the-tested-commit.md) | Deploy only the exact commit that passed CI, through a deploy hook |
| [0005](0005-separate-car-and-truck-routing.md) | Car reference routes and truck routes are separate engines with no silent fallback |
| [0006](0006-keep-source-captures-verbatim.md) | Keep official source captures verbatim and verify them by hash |
