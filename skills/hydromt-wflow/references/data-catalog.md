# Data Catalog (plugin-local view)

What `hydromt_wflow` expects from the HydroMT data catalog. Generic catalog schema, driver/adapter mechanics, and CRS/units conventions live in the `hydromt` skill and the parent HydroMT docs; this file scopes to plugin-specific source names and v1 catalog gotchas.

Source anchors: HydroMT-Wflow build and catalog-selection guidance ([@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-docs](bibliography.md#^hydromt-docs)).

## Sources the plugin reaches for

Setup methods reach into the catalog by name. The catalog must supply rows resolving to the following sources (or aliases composed via `-d`):

- **Topography / Rivers** — hydrography raster (e.g., `merit_hydro`), basin-index source (`merit_hydro_index`), river-geometry vector source (`hydro_rivers_lin`) [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).
- **Reservoirs and Lakes** — `hydro_reservoirs`, `hydro_lakes`. Optional reservoir time-series source (e.g., Global Water Watch).
- **Landuse** — one of `globcover`, `vito`, `corine`, each paired with a default mapping table (e.g., `globcover_mapping_default`).
- **Soil** — `soilgrids` with a pedotransfer-function choice (`brakensiek` or `cosby`).
- **Forcing (SBM only)** — `era5` or equivalent for precipitation, temperature, reference evapotranspiration. Sediment has no forcing-setup methods.
- **Sediment-specific** — riverbed sediment source for `setup_riverbedsed`, canopy-height source for `setup_canopymaps`.

## Predefined catalogs

Three catalogs ship with HydroMT and are selected by name at the CLI:

- `artifact_data` — small worked example around the Piave river. Useful for tests and demos; do not rely on it for real builds.
- `deltares_data` — internal Deltares P-drive catalog. Available only inside Deltares networks.
- User-supplied YAML — pass via `-d path/to/catalog.yml`. Multiple `-d` flags compose; user catalogs override or extend the predefined ones.

Source: SBM and Sediment build documentation ([@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-sediment-build](bibliography.md#^hydromt-wflow-sediment-build)).

## V1 catalog gotchas (plugin-specific)

These are the catalog-side rules that survive in this skill (rather than the parent `hydromt`):

- **`setup_constant_pars` parameter names (v1)** — takes Wflow.jl parameter names directly (e.g., `snowpack__degree_day_coefficient`), not HydroMT-rewritten names. Pre-v1 scripts pass renamed keys; v1 rejects them [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).
- **`setup_lulcmaps` mapping-table columns (v1)** — column names in user-supplied landuse mapping tables changed at v1. Audit any custom mapping CSVs against the v1 contract [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).

## Projection expectations

The plugin does not reproject hydrography. The built model takes the hydrography CRS as its own. When a different CRS is needed, reproject upstream and add the reprojected source to the catalog [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).

## What is out of scope here

- Generic catalog YAML schema, drivers, adapters, URI resolution, cache, credentials — `hydromt` skill.
- Low-level CRS, NetCDF, units, calendar checks on the catalog inputs — `python-geospatial`.
- Forcing generation — `weathergenr` or `climate-projections`.
