---
name: hydromt-wflow
description: >
  Use when building, updating, or clipping Wflow models with the
  hydromt_wflow plugin. Trigger when WflowSbmModel, WflowSedimentModel,
  hydromt build wflow_sbm, hydromt update wflow_sediment, setup_basemaps, or
  setup_rivers appear. Invoke when reviewing a wflow build YAML or plugin
  catalog.
theme: modeling
version: v0.2.0
---

# HydroMT-Wflow

## Scope

Plugin-specific guidance for `hydromt_wflow`: the bridge between a HydroMT data catalog and a runnable Wflow.jl model. Covers `WflowSbmModel` and `WflowSedimentModel` build/update/clip workflows, the plugin's `setup_*` method vocabulary, the catalog variables the plugin reaches for, and the seam — `wflow_sbm.toml` (or `wflow_sediment.toml`) + `staticmaps.nc` + `staticgeoms/` — that hands off to the `wflow` skill. Authority starts at the plugin's CLI/Python API and ends at the produced model bundle.

## Non-Goals

- Use `hydromt` for generic catalog mechanics, region delineation, workflow YAML syntax shared across plugins, and parent CLI/API conventions.
- Use `wflow` for Wflow.jl TOML semantics beyond what `setup_config` writes, simulator runs, log inspection, warm-state contracts, and output interpretation.
- Use `hydro-model-validation` for observed-vs-simulated performance metrics — this skill stops at build/update outputs.
- Use `python-geospatial` for low-level CRS, NetCDF, calendar, and xarray rules on catalog inputs.
- Use `weathergenr` or `climate-projections` for generating forcing; this plugin consumes forcing, it does not synthesize it.
- Use `snakemake` when wiring `hydromt build wflow_sbm` into a DAG.
- Use `reproducible-computing` for environment locks and packaging `hydromt_wflow` versions.

## Operating Rules

- Choose the model class explicitly: `WflowSbmModel` for hydrology (writes `wflow_sbm.toml`) and `WflowSedimentModel` for sediment transport (writes `wflow_sediment.toml`). The two classes are not interchangeable and not nested; build SBM first when a Sediment model needs an existing hydrologic base ([@hydromt-wflow-user-guide](references/bibliography.md#^hydromt-wflow-user-guide); [@hydromt-wflow-sbm-methods](references/bibliography.md#^hydromt-wflow-sbm-methods); [@hydromt-wflow-sediment-methods](references/bibliography.md#^hydromt-wflow-sediment-methods)).
- Match the CLI entry point to the class: dispatch SBM as `hydromt build wflow_sbm <root> -i <yaml> -d <catalog>` (pre-v1 `wflow` entry point is renamed), and Sediment as `hydromt build wflow_sediment <root> -i <yaml> -d <catalog>` ([@hydromt-wflow-sbm-build](references/bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-migration-guide](references/bibliography.md#^hydromt-wflow-migration-guide)).
- Order the first two build steps: run `setup_basemaps` first (fixes domain, projected grid, and region inside the YAML — not via CLI flag in v1) and `setup_rivers` second (river-derived masks feed reservoirs, gauges, width, floodplains) [@hydromt-wflow-sbm-build](references/bibliography.md#^hydromt-wflow-sbm-build).
- Establish stable outlet identity before calling `setup_outlets`: when the model has a subcatchment map, `setup_outlets` reuses its cell values as outlet IDs; without one, it falls back to sequential IDs from 1 to the number of outlets. Assign and validate subcatchment IDs upstream whenever outlet IDs must join observations, spatial units, or downstream model outputs [@hydromt-wflow-api](references/bibliography.md#^hydromt-wflow-api).
- Respect the per-method "Required Setup Method" column in the docs when ordering remaining `setup_*` steps; the plugin's dependency graph fails fast when violated (e.g., `setup_lulcmaps_with_paddy` requires `setup_soilmaps`) [@hydromt-wflow-sbm-methods](references/bibliography.md#^hydromt-wflow-sbm-methods).
- Reproject hydrography upstream when a CRS other than the default is needed: the built model inherits CRS from the hydrography source, and `setup_basemaps` does not reproject [@hydromt-wflow-sbm-build](references/bibliography.md#^hydromt-wflow-sbm-build).
- Pair every `setup_*` step that touches the TOML with `config.write` in `update` YAML to prevent silent drift between `staticmaps.nc` and `wflow_sbm.toml`; the default writes all components at the end, but partial writes need explicit component-write entries (e.g., `forcing.write`) [@hydromt-wflow-sbm-update](references/bibliography.md#^hydromt-wflow-sbm-update).
- Use `hydromt update wflow_sbm` with a `clip` step for spatial restriction, naming `clip_states` and `clip_forcing` as needed. Prefer `basin` or `subbasin` region kinds for hydrologically coherent clips; bounding boxes are not first-class [@hydromt-wflow-sbm-clip](references/bibliography.md#^hydromt-wflow-sbm-clip).
- Verify the catalog supplies the plugin-named sources before building: `setup_basemaps` reads a hydrography raster plus basin-index source; reservoir methods read `hydro_reservoirs`/`hydro_lakes`; landuse methods pair a raster (`globcover`, `vito`, `corine`) with a default mapping table; soil methods read `soilgrids` with a pedotransfer choice (`brakensiek`, `cosby`); forcing methods read `era5` or equivalent [@hydromt-wflow-sbm-build](references/bibliography.md#^hydromt-wflow-sbm-build).
- Defer generic catalog YAML schema to `hydromt`; only plugin-local catalog gotchas live here. In v1, `setup_constant_pars` takes Wflow.jl parameter names directly (e.g., `snowpack__degree_day_coefficient`) — not HydroMT-rewritten names — and `setup_lulcmaps` mapping-table columns were renamed [@hydromt-wflow-migration-guide](references/bibliography.md#^hydromt-wflow-migration-guide).
- Treat the produced triplet — `wflow_sbm.toml` (or `wflow_sediment.toml`) + `staticmaps.nc` + `staticgeoms/` — as the handoff to the `wflow` skill. Anything before the triplet exists is this skill; anything after is `wflow`. Forcing (`inmaps.nc`) and cold/warm states (`instates.nc`) are produced by SBM `setup_*forcing*` and state methods; Sediment produces neither ([@hydromt-wflow-sbm-methods](references/bibliography.md#^hydromt-wflow-sbm-methods); [@hydromt-wflow-sediment-methods](references/bibliography.md#^hydromt-wflow-sediment-methods)).
- Migrate pre-v1 scripts before relying on them: `WflowModel` is now `WflowSbmModel`; entry point `wflow` is now `wflow_sbm`; the workflow YAML moved from `.ini`-numbered sections to `modeltype`/`global`/`steps` keys; component access changed from `model.grid` to `model.staticmaps.data`. Use `upgrade_to_v1_wflow()` on a model instance for one-shot rewrites of on-disk 0.x models [@hydromt-wflow-migration-guide](references/bibliography.md#^hydromt-wflow-migration-guide).
- Route diagnostic errors by symptom (load `references/model-building.md`): catalog variable not found → catalog mismatch; CRS or grid mismatch on outputs → hydrography projection issue; missing forcing at runtime → SBM `setup_*forcing*` skipped or wrong catalog source; sediment build fails on missing maps → SBM was not built first.

## Workflow

1. Pick the class: `WflowSbmModel` for hydrology, `WflowSedimentModel` for sediment. Confirm the model root path and `mode=("w"|"r")`.
2. Prepare the catalog: confirm hydrography, rivers, reservoirs, landuse, soil, and forcing sources resolve by the names the plugin reaches for; pin or compose with `-d` flags. Defer generic schema to `hydromt`.
3. Author the workflow YAML: `modeltype`, `global`, `steps`. Put `setup_basemaps` first (with region), `setup_rivers` second, then dependent `setup_*` methods in dependency order.
4. Build: `hydromt build wflow_sbm <root> -i <yaml> -d <catalog>` (or `wflow_sediment`). Inspect the produced `wflow_sbm.toml`, `staticmaps.nc`, and `staticgeoms/`.
5. Update or clip incrementally: `hydromt update wflow_sbm <root> -i <update.yaml>`. Pair touched components with `config.write` to prevent TOML/staticmaps drift.
6. Hand off the produced triplet to the `wflow` skill for TOML review, smoke run, and execution. Stop at the triplet.

## Verification

- Confirm the chosen class (`WflowSbmModel` vs `WflowSedimentModel`), entry point (`wflow_sbm` vs `wflow_sediment`), and that the workflow YAML uses v1 keys (`modeltype`, `global`, `steps`).
- Verify the catalog resolves every named data source the workflow YAML reads; report unresolved sources as a build blocker.
- Confirm `setup_basemaps` ran first with a region inside the YAML and that the produced model CRS matches the hydrography source.
- When stable outlet identity matters, confirm that subcatchment-map IDs and `staticgeoms/outlets` IDs agree; report sequential `1..n` outlet IDs as an expected fallback only when no subcatchment map exists.
- Inspect the triplet on disk: `wflow_sbm.toml` (or `wflow_sediment.toml`), `staticmaps.nc`, `staticgeoms/` — plus forcing/state NetCDFs for SBM when relevant.
- Report success when the triplet is present and the workflow YAML completed without missing-source or dependency errors; report failure with the symptom-to-cause route and the catalog/YAML lines that need fixing.
- Hand off behavioral evidence and scoring to `skill-maintenance`; hand off engine-side TOML review and smoke runs to `wflow`.

## Output

- State the chosen class (`WflowSbmModel` / `WflowSedimentModel`), CLI entry point (`wflow_sbm` / `wflow_sediment`), workflow YAML path, catalog file(s) used, and produced model root.
- Confirm the triplet on disk: `wflow_sbm.toml` (or `wflow_sediment.toml`), `staticmaps.nc`, `staticgeoms/` — plus forcing (`inmaps.nc`) and states (`instates.nc`) for SBM when produced.
- Separate plugin-side issues (catalog mismatch, dependency-order errors, projection surprises) from engine-side issues (TOML run errors, missing outputs) and hand off the engine-side set to `wflow`.
- Report remaining risk: skipped catalog resolution checks, missing optional sources, unverified migration of pre-v1 scripts.

## References

- `references/user-guide-index.md` — one-line gloss of each user-guide chapter; the entry-point index. Load when orienting on the plugin docs for the first time.
- `references/sbm-methods.md` — `WflowSbmModel` `setup_*` method groupings, dependency anchors, and the SBM-specific decisions (kinematic vs local-inertial, glaciers, water demands, cold states). Load when authoring an SBM build YAML or deciding which methods to include.
- `references/sediment-methods.md` — `WflowSedimentModel` `setup_*` method groupings and what diverges from SBM (no forcing, no states, narrower method set, sediment-on-top-of-SBM pattern). Load when authoring a sediment build or update YAML.
- `references/model-building.md` — build/update/clip lifecycle, region kinds, projection rules, common failure modes by symptom. Load when a build/update is failing or when choosing between build and update for a change.
- `references/data-catalog.md` — plugin-named data sources, predefined catalogs (`artifact_data`, `deltares_data`), v1 catalog gotchas (parameter naming, mapping-table columns). Load when assembling or auditing a catalog for the plugin.
- `references/api-reference.md` — router into `WflowSbmModel`, `WflowSedimentModel`, advanced API; curated shortlist, not enumeration. Load when scripting against the Python API rather than the CLI.
- `references/bibliography.md` — portable citation resolver for citation keys used by this skill and sibling references.
