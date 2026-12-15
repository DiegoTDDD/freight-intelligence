# 0002. Choose forecasting baselines on validation only

Status: accepted

## Context
With short annual and monthly histories it is easy to pick, after the fact, the model that looks
best on the final years.

## Decision
Every forecast compares a fixed set of baselines (including persistence). The model is chosen on
the validation period alone; the last years stay reserved as a test and are reported as they come
out, including when a competing baseline scores better.

## Consequences
Some published forecasts use a model that loses on the reserved test. The README and the docs show
both numbers, so the choice can be audited instead of trusted.
