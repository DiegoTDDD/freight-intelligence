# 0005. Separate car and truck routing

Status: accepted

## Context
OSRM's public car profile ignores height, weight and hazardous-material restrictions. Showing a
car route when a truck route fails would look like a valid truck plan.

## Decision
The car reference engine (OSRM) and the truck engine (Valhalla, with explicit dimensions, weight,
axles and hazmat settings) are separate choices in the UI and API. A failed truck request returns
an error; it never falls back to the car route.

## Consequences
Users sometimes get no route instead of a wrong one. Neither engine certifies current road
conditions for dispatch, and the docs say so.
