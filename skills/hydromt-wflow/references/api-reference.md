# API Reference (router)

Router into the `hydromt_wflow` Python API. The per-method detail lives on the live docs site; this file names the high-traffic entry points only and points outward. Do not treat this as an enumeration [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).

## Public model classes

- **`hydromt_wflow.WflowSbmModel`** — SBM model. Inherits from `WflowBaseModel`. Construct as `WflowSbmModel(root="path/to/model", mode="w" | "r")`. Setup methods are bound methods on the instance; component data is reached through `.staticmaps.data`, `.forcing.data`, `.geoms.data`, `.config.data` [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).
- **`hydromt_wflow.WflowSedimentModel`** — Sediment model. Mirrors the SBM class shape with the narrower method set documented in `sediment-methods.md` [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).

## Anchor methods for every build

These are the high-traffic methods called out for the build path; the per-method API page is the authoritative reference for arguments.

- `setup_basemaps(...)` — mandatory first; fixes domain, projected grid, CRS, region.
- `setup_rivers(...)` — mandatory second; river masks feed downstream methods.
- `setup_config(...)` — writes TOML keys; pair with `config.write` on partial updates.

## Migration helpers

- `WflowSbmModel.upgrade_to_v1_wflow()` / `WflowSedimentModel.upgrade_to_v1_wflow()` — one-shot migration for on-disk 0.x models [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).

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
- HydroMT core API (catalog, region, model base) — `hydromt` skill.
- Wflow.jl Julia API — `wflow` skill.
