# hydromt_wflow plugin

Load when building, updating, or clipping a Wflow model with the `hydromt_wflow` plugin: `WflowSbmModel` and `WflowSedimentModel` workflows, the plugin's `setup_*` vocabulary, the catalog variables it reaches for, and the handoff triplet (`wflow_sbm.toml` or `wflow_sediment.toml`, `staticmaps.nc`, `staticgeoms/`). Generic catalog mechanics, region delineation, and workflow YAML syntax shared across plugins stay in `SKILL.md`.

Out of scope here: Wflow.jl TOML semantics beyond what `setup_config` writes, simulator runs, and warm-state contracts (`wflow`); observed-versus-simulated performance (`hydrologic-modeling`); generating forcing (`weather-generation`, `climate-projections`); wiring builds into a DAG (`snakemake`).

## Operating rules


- Choose the model class explicitly: `WflowSbmModel` for hydrology (writes `wflow_sbm.toml`) and `WflowSedimentModel` for sediment transport (writes `wflow_sediment.toml`). The two classes are not interchangeable and not nested; build SBM first when a Sediment model needs an existing hydrologic base ([@hydromt-wflow-user-guide](bibliography.md#^hydromt-wflow-user-guide); [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods); [@hydromt-wflow-sediment-methods](bibliography.md#^hydromt-wflow-sediment-methods)).
- Match the CLI entry point to the class: dispatch SBM as `hydromt build wflow_sbm <root> -i <yaml> -d <catalog>` (pre-v1 `wflow` entry point is renamed), and Sediment as `hydromt build wflow_sediment <root> -i <yaml> -d <catalog>` ([@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide)).
- Order the first two build steps: run `setup_basemaps` first (fixes domain, projected grid, and region inside the YAML — not via CLI flag in v1) and `setup_rivers` second (river-derived masks feed reservoirs, gauges, width, floodplains) [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).
- Establish stable outlet identity before calling `setup_outlets`: when the model has a subcatchment map, `setup_outlets` reuses its cell values as outlet IDs; without one, it falls back to sequential IDs from 1 to the number of outlets. Assign and validate subcatchment IDs upstream whenever outlet IDs must join observations, spatial units, or downstream model outputs [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).
- Respect the per-method "Required Setup Method" column in the docs when ordering remaining `setup_*` steps; the plugin's dependency graph fails fast when violated (e.g., `setup_lulcmaps_with_paddy` requires `setup_soilmaps`) [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods).
- For a change of grid or a basin clip, follow the [hydrography preparation and connectivity checks](wflow-model-building.md#projection).
- Pair every `setup_*` step that touches the TOML with `config.write` in `update` YAML to prevent silent drift between `staticmaps.nc` and `wflow_sbm.toml`; the default writes all components at the end, but partial writes need explicit component-write entries (e.g., `forcing.write`) [@hydromt-wflow-sbm-update](bibliography.md#^hydromt-wflow-sbm-update).
- Use `hydromt update wflow_sbm` with a `clip` step for spatial restriction, naming `clip_states` and `clip_forcing` as needed. Prefer `basin` or `subbasin` region kinds for hydrologically coherent clips; bounding boxes are not first-class [@hydromt-wflow-sbm-clip](bibliography.md#^hydromt-wflow-sbm-clip).
- Verify the catalog supplies the plugin-named sources before building: `setup_basemaps` reads a hydrography raster plus basin-index source; reservoir methods read `hydro_reservoirs`/`hydro_lakes`; landuse methods pair a raster (`globcover`, `vito`, `corine`) with a default mapping table; soil methods read `soilgrids` with a pedotransfer choice (`brakensiek`, `cosby`); forcing methods read `era5` or equivalent [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).
- Generic catalog YAML schema stays in `SKILL.md` and `data-catalog.md`; only plugin-local catalog gotchas live here. In v1, `setup_constant_pars` takes Wflow.jl parameter names directly (e.g., `snowpack__degree_day_coefficient`) — not HydroMT-rewritten names — and `setup_lulcmaps` mapping-table columns were renamed [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).
- Treat the produced triplet — `wflow_sbm.toml` (or `wflow_sediment.toml`) + `staticmaps.nc` + `staticgeoms/` — as the handoff to the `wflow` skill. Route by operation: generic catalogs follow `SKILL.md`; plugin build/update/clip, including changes to an existing triplet, remain here; engine execution belongs to `wflow`; scientific assessment belongs to `hydrologic-modeling`. Forcing (`inmaps.nc`) and cold/warm states (`instates.nc`) are produced by SBM `setup_*forcing*` and state methods; Sediment produces neither ([@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods); [@hydromt-wflow-sediment-methods](bibliography.md#^hydromt-wflow-sediment-methods)).
- Migrate pre-v1 scripts before relying on them: `WflowModel` is now `WflowSbmModel`; entry point `wflow` is now `wflow_sbm`; workflow YAML uses `modeltype`/`global`/`steps`; component access changed from `model.grid` to `model.staticmaps.data`. For on-disk model conversion, select the helper for the installed plugin version using [migration helpers](wflow-api-reference.md#migration-helpers). Script/YAML migration remains separate from model conversion [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).
- Route diagnostic errors by symptom (load `wflow-model-building.md`): catalog variable not found → catalog mismatch; CRS or grid mismatch on outputs → hydrography projection issue; missing forcing at runtime → SBM `setup_*forcing*` skipped or wrong catalog source; sediment build fails on missing maps → SBM was not built first.

## Workflow

1. Pick the class: `WflowSbmModel` for hydrology, `WflowSedimentModel` for sediment. Confirm the model root path and `mode=("w"|"r")`.
2. Prepare the catalog: confirm hydrography, rivers, reservoirs, landuse, soil, and forcing sources resolve by the names the plugin reaches for; pin or compose with `-d` flags. Generic schema follows `data-catalog.md`.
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
- Hand off engine-side TOML review and smoke runs to `wflow`.

## Output

- State the chosen class (`WflowSbmModel` / `WflowSedimentModel`), CLI entry point (`wflow_sbm` / `wflow_sediment`), workflow YAML path, catalog file(s) used, and produced model root.
- Confirm the triplet on disk: `wflow_sbm.toml` (or `wflow_sediment.toml`), `staticmaps.nc`, `staticgeoms/` — plus forcing (`inmaps.nc`) and states (`instates.nc`) for SBM when produced.
- Separate plugin-side issues (catalog mismatch, dependency-order errors, projection surprises) from engine-side issues (TOML run errors, missing outputs) and hand off the engine-side set to `wflow`.
- Report remaining risk: skipped catalog resolution checks, missing optional sources, unverified migration of pre-v1 scripts.

## Detail references

- `wflow-user-guide-index.md` — one-line gloss of each user-guide chapter. Load when orienting on the plugin docs for the first time.
- `wflow-sbm-methods.md` — `WflowSbmModel` `setup_*` groupings, dependency anchors, and SBM-specific decisions. Load when authoring an SBM build YAML.
- `wflow-sediment-methods.md` — `WflowSedimentModel` `setup_*` groupings and what diverges from SBM. Load when authoring a sediment build or update YAML.
- `wflow-model-building.md` — build/update/clip lifecycle, region kinds, projection rules, failure modes by symptom. Load when a build or update fails, or when choosing between build and update.
- `wflow-data-catalog.md` — plugin-named data sources, predefined catalogs, v1 catalog gotchas. Load when assembling or auditing a catalog for the plugin.
- `wflow-api-reference.md` — router into `WflowSbmModel`, `WflowSedimentModel`, and the advanced API. Load when scripting against the Python API.
