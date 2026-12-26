---
name: hydromt
description: >
  Use when building, updating, configuring, validating, or reviewing HydroMT
  model setup. Trigger when HydroMT YAML, model plugins, data catalogs,
  CLI/Python API use, plugin migration, or generated model artifacts are
  involved, including Wflow builds with the hydromt_wflow plugin:
  WflowSbmModel, WflowSedimentModel, hydromt build wflow_sbm, hydromt update
  wflow_sediment, setup_basemaps, setup_rivers, or a clip step. Invoke when
  build/update outputs or a wflow build YAML need trust checks.
theme: modeling
version: v0.1.0
---

# HydroMT

## Scope

HydroMT build/update workflow guidance for model plugins, workflow YAML, data catalogs, CLI/API usage, generated model folders, validation order, and migration from HydroMT 0.x to 1.x. Includes the `hydromt_wflow` plugin: `WflowSbmModel` and `WflowSedimentModel` build, update, and clip workflows up to the handoff triplet (`references/wflow-plugin.md`).

## Non-Goals

- Use `wflow` for engine-side TOML review, forcing acceptance, and Wflow.jl runs.
- Use `python-geospatial` for low-level CRS, raster/vector, xarray, and NetCDF/Zarr coding rules.
- Use `scientific-workflows` for environment locks, provenance, rerun contracts, and archival packaging.
- Use `snakemake` when HydroMT commands are being wired into a broader DAG.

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
- Before rebuilding an edited model, identify calibrated parameters, corrected gauges and other authored changes. Encode each adjustment as a replayable input or setup step where practical. Otherwise keep the edited baseline, rebuild in a fresh root and compare the affected components before replacing it.
- Pin HydroMT and plugin versions in the project environment lock file.
- Check CRS, bounds, resolution, nodata, units, time axis, and generated config paths before debugging model-engine behavior.
- For a Wflow build, update, or clip, load `references/wflow-plugin.md` before authoring or reviewing the workflow YAML; it carries the class choice, `setup_*` ordering, outlet identity, and catalog-source rules.

## References

- Concepts, architecture, CLI/API, plugins: `references/concepts.md`
- Build/update workflow YAML, regions, scenario copies: `references/build-update.md`
- Data catalog schema, drivers, adapters, cache, credentials: `references/data-catalog.md`
- Validation, debugging order, provenance: `references/validation.md`
- HydroMT 1.x API migration traps: `references/api-1x-migration.md`
- Catalog v0 to v1 translation tables: `references/catalog-schema-v0-to-v1.md`
- `hydromt_wflow` plugin rules, workflow, verification, and its detail references (`wflow-*.md`): `references/wflow-plugin.md`
- Portable source resolver: `references/bibliography.md`

## Verification

- Reopen the written model for the operation-specific checks in [validation](references/validation.md). For a build, trace a consequential input to its generated component. For a scenario update, verify the intended difference from baseline. For a drainage-domain clip, verify connectivity to the retained outlets.
- Confirm the result against the contract from the first rule.
- Report skipped validation, unresolved catalog credentials, manual edits, and residual risk.

## Output

- State the HydroMT plugin/model type, workflow YAML, catalog sources, validation result, generated artifact path, and remaining risk.
- Separate HydroMT build/update issues from model-engine execution or scientific validation issues.
- Hand off engine-specific Wflow issues to `wflow` and reproducibility packaging to `scientific-workflows`.
