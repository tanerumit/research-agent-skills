# API Reference (router)

Router into the `hydromt_wflow` Python API. The per-method detail lives on the live docs site; this file names the high-traffic entry points only and points outward. Do not treat this as an enumeration [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).

## Public model classes

- **`hydromt_wflow.WflowSbmModel`** — SBM model. Inherits from `WflowBaseModel`. Construct as `WflowSbmModel(root="path/to/model", mode="w" | "r")`. Setup methods are bound methods on the instance; component data is reached through `.staticmaps.data`, `.forcing.data`, `.geoms.data`, `.config.data` [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).
- **`hydromt_wflow.WflowSedimentModel`** — Sediment model. Mirrors the SBM class shape with the narrower method set documented in `wflow-sediment-methods.md` [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).

## Anchor methods for every build

These are the high-traffic methods called out for the build path; the per-method API page is the authoritative reference for arguments.

- `setup_basemaps(...)` — mandatory first; fixes domain, projected grid, CRS, region.
- `setup_rivers(...)` — mandatory second; river masks feed downstream methods.
- `setup_config(...)` — writes TOML keys; pair with `config.write` on partial updates.

## Migration helpers

Check the installed `hydromt_wflow` version and intended Wflow.jl target before choosing a converter:

- **Plugin 1.0.x:** `upgrade_to_v1_wflow()` on a model instance converts on-disk pre-1.0 Wflow models.
- **Plugin 1.1.0 onward:** use `hydromt_wflow upgrade` or the `upgrade_model()` function. Version 1.1.0 removed the model methods `upgrade_to_v1_wflow()` and `upgrade_to_latest`. The CLI copies the model into a new directory and upgrades it without requiring a model instance.

Check the installed command's `--help` or matching API documentation for arguments and supported targets; do not assume that the converter's latest target matches the project's pinned Wflow.jl engine. These helpers convert model artifacts; update Python callers and build YAML separately.
Sources: [migration guide](bibliography.md#^hydromt-wflow-migration-guide) and [1.1.0 release notes](https://github.com/Deltares/hydromt_wflow/releases/tag/v1.1.0).

When porting a Wflow Python caller, inspect its component accessors and write lifecycle in the installed plugin. If a staticmaps write leaves a temporary NetCDF file, complete the documented finalization step and reopen the canonical file from a fresh model instance to verify a changed value. Check the names accepted by the installed setup_constant_pars method against the mapping below.

## CSDMS Standard Names — `setup_constant_pars` quick map

Common short → CSDMS translations (look up the rest in `hydromt_wflow.naming` and `hydromt_wflow.version_upgrade`):

| short | CSDMS Standard Name |
|---|---|
| `KsatHorFrac` | `subsurface_water__horizontal_to_vertical_saturated_hydraulic_conductivity_ratio` |
| `Cfmax` | `snowpack__degree_day_coefficient` |
| `WHC` | `snowpack__liquid_water_holding_capacity` |
| `TT` | `atmosphere_air__snowfall_temperature_threshold` |
| `TTI` | `atmosphere_air__snowfall_temperature_interval` |
| `TTM` | `snowpack__melting_temperature_threshold` |
| `G_Cfmax` | `glacier_ice__degree_day_coefficient` |
| `MaxLeakage` | `soil_water_saturated_zone_bottom__max_leakage_volume_flux` |
| `InfiltCapPath` | `compacted_soil_surface_water__infiltration_capacity` |
| `InfiltCapSoil` | (deprecated in 1.x — drop) |

## Advanced API (for plugin developers)

- **`WflowBaseModel`** — shared parent of the two public classes.
- **`workflows.*`** — lower-level module the `setup_*` methods compose.
- **Component classes** (`ConfigComponent`, `GridComponent`, etc.) — owned by HydroMT core; the plugin uses them.
- **Utility helpers** — data processing and file I/O.

Source: HydroMT-Wflow API reference [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).

## CLI verbs (paired with the API)

The CLI surface dispatches through the parent HydroMT `hydromt` entry point with the plugin model type:

- `hydromt build wflow_sbm <root> -i <yaml> -d <catalog>`
- `hydromt update wflow_sbm <root> -i <yaml>`
- `hydromt build wflow_sediment <root> -i <yaml> -d <catalog>`
- `hydromt update wflow_sediment <root> -i <yaml>`

Pre-v1 entry point `wflow` is renamed to `wflow_sbm` [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).

## What is out of scope here

- Full method enumeration with arguments — online API docs [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).
- HydroMT core API (catalog, region, model base) — `SKILL.md` and the core references.
- Wflow.jl Julia API — `wflow` skill.
