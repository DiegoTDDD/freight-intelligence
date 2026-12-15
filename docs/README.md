# Documentation

Start with [project_details.md](project_details.md) for the whole system, or the
[README](../README.md) for the short version. Design decisions are in [adr/](adr/).

## United States (FAF5)

| Page | What it covers |
| --- | --- |
| [annual_forecast.md](annual_forecast.md) | Annual scenario baselines on the Gold KPI table |
| [temporal_evaluation.md](temporal_evaluation.md) | Temporal baseline evaluation |
| [historical_evaluation.md](historical_evaluation.md) | Evaluation of historical observations |
| [faf_historical.md](faf_historical.md) | Archived FAF5.5.1 historical estimate evaluation |

## Brazil

| Page | What it covers |
| --- | --- |
| [brazil_rail.md](brazil_rail.md) | ANTT railway freight and historical forecasts |
| [brazil_road.md](brazil_road.md) | Published regional road freight flows |
| [brazil_road_history.md](brazil_road_history.md) | Reported monthly road movement history |
| [brazil_road_od.md](brazil_road_od.md) | ANTT state origin–destination movements |
| [brazil_water.md](brazil_water.md) | ANTAQ navigation and regional references |
| [brazil_water_history.md](brazil_water_history.md) | Monthly ANTAQ port handling history |
| [brazil_water_ports.md](brazil_water_ports.md) | Cabotage origin–destination transport |
| [brazil_inland.md](brazil_inland.md) | Transport on inland waterways |
| [brazil_air.md](brazil_air.md) | ANAC airport and stage freight |
| [brazil_gas_history.md](brazil_gas_history.md) | ANP gas history and source-cell diagnostics |
| [brazil_modes.md](brazil_modes.md) | Multimodal indicators |
| [brazil_modal_forecasts.md](brazil_modal_forecasts.md) | Port and oil-pipeline baselines |
| [source_refresh.md](source_refresh.md) | How source revisions are audited and promoted |

## Planning and optimization

| Page | What it covers |
| --- | --- |
| [transport_optimization.md](transport_optimization.md) | Transport scenario optimization |
| [scenario_planner.md](scenario_planner.md) | Interactive scenario planner |
| [operating_comparison.md](operating_comparison.md) | Observed flows against the same-network optimum |
| [road_routing.md](road_routing.md) | Routing on a supplied road graph |
| [car_routes.md](car_routes.md) | Real-road car reference routes (OSRM) |
| [truck_routing.md](truck_routing.md) | Truck-aware routing (Valhalla) |
| [trip_planning.md](trip_planning.md) | Corridor tolls and selected duty checks |
| [weekly_duty.md](weekly_duty.md) | Declared seven-day duty review |

## Running it

| Page | What it covers |
| --- | --- |
| [dashboard.md](dashboard.md) | Local dashboard |
| [api.md](api.md) | Read-only API |
| [api_authentication.md](api_authentication.md) | API keys |
| [independent_api.md](independent_api.md) | The hosted public snapshot API |
| [runtime_dependencies.md](runtime_dependencies.md) | Versioned API runtime |
| [docker.md](docker.md) | Local API with Docker |
| [deployment.md](deployment.md) | HTTPS deployment configuration (reviewed, not deployed) |
| [recovery.md](recovery.md) | Rebuilding the demo from a recovery copy |
| [memory_incident.md](memory_incident.md) | The 2026-11-13 hosted memory incident |
| [portfolio_evidence.md](portfolio_evidence.md) | Evidence that does not need a running server |
