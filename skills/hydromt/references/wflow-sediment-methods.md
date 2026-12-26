# Sediment Methods (`WflowSedimentModel`)

Decision-oriented reference for the `setup_*` method set on `WflowSedimentModel`. Canonical list in the online Sediment methods documentation [@hydromt-wflow-sediment-methods](bibliography.md#^hydromt-wflow-sediment-methods).

## Groups and what diverges from SBM

The Sediment method set mirrors the SBM skeleton but is much shorter and writes a separate TOML (`wflow_sediment.toml`) plus its own staticmaps and geometries.

- **Configuration** — `setup_config`. Same shape as SBM but writes sediment-specific keys.
- **Topography and Rivers** — `setup_basemaps`, `setup_rivers`, plus `setup_riverbedsed` (sediment-specific; bed-sediment characteristics).
- **Reservoirs** — `setup_natural_reservoirs` (lakes) and `setup_reservoirs` (controlled, with sediment-trapping efficiency). **No glacier methods.**
- **Land Use and Vegetation** — `setup_lulcmaps`, plus `setup_canopymaps` (canopy height for splash erosion).
- **Soil** — one method only, with USLE K-factor choice.
- **Output Locations** — `setup_gauges`, `setup_outlets`. Same as SBM.
- **Migration** — select the version-specific [migration helper](wflow-api-reference.md#migration-helpers).

## What is absent (vs SBM)

- **Forcing setup** — Sediment has no `setup_precip_forcing` / `setup_temp_pet_forcing`. Sediment is driven by hydrologic state from the SBM model running alongside.
- **States** — no cold-state initialization methods.
- **Water demand and allocation** — absent.
- **Glaciers** — absent.

Source anchor: Sediment methods and components documentation [@hydromt-wflow-sediment-methods](bibliography.md#^hydromt-wflow-sediment-methods).

## Build pattern: sediment on top of SBM

The plugin treats Sediment as additive to a hydrologic base. The canonical pattern:

1. Build the SBM model first (`WflowSbmModel`, `hydromt build wflow_sbm`).
2. Add Sediment on top with `hydromt update wflow_sediment <sbm-root> -i sediment_build.yml`. The Sediment workflow reads the SBM TOML, attaches sediment-specific staticmaps (river bed sediment, canopy, sediment-aware soil), and writes `wflow_sediment.toml` referencing the same geometry.

Source anchor: Sediment build documentation [@hydromt-wflow-sediment-build](bibliography.md#^hydromt-wflow-sediment-build).

## Decision points

- **USLE K-factor** — chosen at `setup_soilmaps` time; controls soil erodibility parameterization.
- **Reservoir trapping** — `setup_reservoirs` writes sediment trapping efficiency; absent from SBM's reservoir setup.
- **Canopy height** — `setup_canopymaps` is the only sediment-specific vegetation method beyond the shared `setup_lulcmaps`.

## What is out of scope here

- The SBM method set — load `wflow-sbm-methods.md`.
- Catalog variables for the sediment-specific sources (riverbed, canopy) — load `wflow-data-catalog.md`.
- Wflow.jl sediment simulator behavior — defer to `wflow`.
