# SBM Methods (`WflowSbmModel`)

Decision-oriented reference for the `setup_*` method set on `WflowSbmModel`. The canonical method list and per-method "Required Setup Method" dependencies live in the online SBM methods documentation; this file does not duplicate that table — it routes into it and calls out the load-bearing decisions [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods).

## Groups and component targets

The SBM `setup_*` set is grouped by concern in the user guide. Each group writes to one or more model components (`config` = TOML, `staticmaps`, `geoms`, `forcing`, `states`).

- **Configuration (`setup_config`)** — writes TOML keys directly. Pair with every component-writing step to prevent TOML/staticmaps drift.
- **Topography and Rivers** — `setup_basemaps` (mandatory first; fixes domain, grid, CRS), `setup_rivers` (mandatory second; produces river masks, width, slope), `setup_riverwidth`, `setup_floodplains_*`.
- **Reservoirs and Glaciers** — `setup_reservoirs` (controlled), `setup_natural_reservoirs` (lakes), `setup_glaciers`. Sediment lacks glaciers entirely.
- **Land Use and Vegetation** — `setup_lulcmaps`, `setup_lulcmaps_with_paddy` (depends on `setup_soilmaps`), `setup_laimaps`.
- **Soil** — `setup_soilmaps` with a pedotransfer-function choice (`brakensiek`, `cosby`).
- **Water Demand and Allocation** — SBM-only; absent from Sediment.
- **Forcing** — `setup_precip_forcing`, `setup_temp_pet_forcing`. Writes `inmaps.nc`. SBM-only.
- **States** — cold-state initialization methods. SBM-only.
- **Output Locations** — `setup_gauges`, `setup_outlets`. Write `staticmaps` and `geoms`.
- **Utilities** — `setup_1dmodel_connection` (downstream 1D river-model coupling); for model conversion, select the version-specific [migration helper](wflow-api-reference.md#migration-helpers).

Source anchor: SBM methods and components documentation [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods).

## Decision points

- **Routing flavour** — `WflowSbmModel` produces inputs for either kinematic-wave or local-inertial routing on river and land. The choice is written through `setup_config`; the simulator side is the `wflow` skill's concern [@hydromt-wflow-user-guide](bibliography.md#^hydromt-wflow-user-guide).
- **Glaciers** — include only when the basin has glaciated area; otherwise omit `setup_glaciers`.
- **Reservoirs vs lakes** — `setup_reservoirs` for controlled storages, `setup_natural_reservoirs` for lakes. Source-by-source, the catalog determines which is reachable.
- **Forcing source** — `era5` is the typical catalog default; user-supplied forcing must satisfy `setup_precip_forcing` / `setup_temp_pet_forcing` variable expectations [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).

## Dependency discipline

Each `setup_*` declares its required predecessors in the user-guide table. The build YAML must respect this order; the plugin fails fast when a dependency is unmet. The two non-negotiable anchors are `setup_basemaps` (first) and `setup_rivers` (second).

Anchor: SBM methods and components documentation [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods).

## What is out of scope here

- The Sediment method set — load `wflow-sediment-methods.md`.
- Workflow YAML mechanics beyond SBM specifics — load `wflow-model-building.md` or `build-update.md`.
- Catalog variable expectations — load `wflow-data-catalog.md`.
- Python API call shape (`WflowSbmModel(root=..., mode=...)`) — load `wflow-api-reference.md`.
