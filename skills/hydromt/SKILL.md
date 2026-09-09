---
name: hydromt
description: >
  Use when building, updating, configuring, validating, or reviewing HydroMT
  model setup. Trigger when HydroMT YAML, model plugins, data catalogs,
  CLI/Python API use, plugin migration, or generated model artifacts are
  involved. Invoke when build/update outputs need trust checks.
theme: modeling
version: v0.1.0
---

# HydroMT

## Scope

HydroMT build/update workflow guidance for model plugins, workflow YAML, data catalogs, CLI/API usage, generated model folders, validation order, and migration from HydroMT 0.x to 1.x.

## Non-Goals

- Use `wflow` for Wflow.jl TOML, staticmaps, forcing, and model-engine runs.
- Use `python-geospatial` for low-level CRS, raster/vector, xarray, and NetCDF/Zarr coding rules.
- Use `reproducible-computing` for environment locks, provenance, rerun contracts, and archival packaging.
- Use `snakemake` when HydroMT commands are being wired into a broader DAG.
- Treat the role/skill boundary as delivery versus rules: modeling roles own model setup decisions; this skill supplies HydroMT-specific checks.

HydroMT prepares model instances from data catalogs, model components, and workflow YAML. Keep it responsible for build/update inputs; model-engine execution and scientific validation are separate work.

## Use For

- HydroMT build/update workflows for Wflow, SFINCS, FIAT, and other plugins.
- Workflow YAML with `modeltype`, `global`, and `steps`.
- Data catalog entries, drivers, adapters, URI resolution, cache, CRS, units, and metadata.
- Migration from HydroMT 0.x to 1.x APIs, catalogs, or plugin code.
- Reviewing generated model folders before model-engine runs.

## Rules

- Start from an explicit contract: model type/plugin, region, CRS/resolution, period, forcing/scenarios, catalogs, and required outputs.
- Use explicit, versioned catalogs. Do not rely on default `artifact_data` outside examples or tests.
- Validate workflow and catalog inputs with `hydromt check` before trusting generated artifacts.
- Keep build, update, engine run, analysis, and validation separate.
- Treat generated model folders as products. Preserve manual edits by rebuilding from config/catalog or writing scenario copies.
- Pin HydroMT and plugin versions in the project environment lock file.
- Check CRS, bounds, resolution, nodata, units, time axis, and generated config paths before debugging model-engine behavior.

## References

- Concepts, architecture, CLI/API, plugins: `references/concepts.md`
- Build/update workflow YAML, regions, scenario copies: `references/build-update.md`
- Data catalog schema, drivers, adapters, cache, credentials: `references/data-catalog.md`
- Validation, debugging order, provenance: `references/validation.md`
- HydroMT 1.x API migration traps: `references/api-1x-migration.md`
- Catalog v0 to v1 translation tables: `references/catalog-schema-v0-to-v1.md`
- Portable source resolver: `references/bibliography.md`

## Verification

- Run or request `hydromt check` for workflow and catalog inputs before trusting generated artifacts.
- Confirm model type/plugin, region, CRS/resolution, period, forcing/scenarios, catalogs, and required outputs.
- Inspect generated config paths, CRS, bounds, resolution, nodata, units, and time axis before blaming model-engine behavior.
- Report skipped validation, unresolved catalog credentials, manual edits, and residual risk.

## Output

- State the HydroMT plugin/model type, workflow YAML, catalog sources, validation result, generated artifact path, and remaining risk.
- Separate HydroMT build/update issues from model-engine execution or scientific validation issues.
- Hand off engine-specific Wflow issues to `wflow` and reproducibility packaging to `reproducible-computing`.

## Cross-References

- `wflow` for Wflow.jl TOML, staticmaps, forcing, and engine runs.
- `snakemake` when HydroMT steps are part of a DAG.
- `reproducible-computing` for environment locks, provenance, and rerun discipline.
