# Model Building (build / update / clip)

Operational reference for the three CLI verbs the plugin dispatches over each model class. Generic HydroMT mechanics — workflow YAML semantics, region kinds, CLI conventions across plugins — live in the `hydromt` skill; this file scopes to wflow-plugin specifics.

## Verbs and call shape

All three verbs dispatch through the parent HydroMT CLI with the plugin entry point as the model-type argument:

- **Build** — `hydromt build wflow_sbm <root> -i <build.yml> -d <catalog.yml>` (or `wflow_sediment`). From-scratch; writes the full output bundle.
- **Update** — `hydromt update wflow_sbm <root> -i <update.yml>`. Re-runs the named `setup_*` steps on an existing model directory; overwrites in place unless `-o <new_root>` redirects.
- **Clip** — dispatched through `update` with a `clip` step in the YAML. Clips staticmaps, forcing, states, geometries, reservoir config, and reservoir rating-curve tables.

Source anchors: SBM build/update/clip docs and parallel Sediment build/update/clip docs ([@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-sbm-update](bibliography.md#^hydromt-wflow-sbm-update); [@hydromt-wflow-sbm-clip](bibliography.md#^hydromt-wflow-sbm-clip); [@hydromt-wflow-sediment-build](bibliography.md#^hydromt-wflow-sediment-build); [@hydromt-wflow-sediment-update](bibliography.md#^hydromt-wflow-sediment-update); [@hydromt-wflow-sediment-clip](bibliography.md#^hydromt-wflow-sediment-clip)).

## Workflow YAML shape (v1)

Three top-level keys:

- `modeltype` — `wflow_sbm` or `wflow_sediment`.
- `global` — catalog defaults, output paths, etc.
- `steps` — ordered list of `setup_*` calls with arguments. Each entry is one method invocation.

Pre-v1 `.ini`-numbered section format is not accepted; use `upgrade_to_v1_wflow()` on the model class to migrate on-disk 0.x models [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).

## Region

`setup_basemaps` carries the region inside the YAML in v1 (not via a CLI flag). The plugin supports `basin` and `subbasin` as first-class region kinds. Bounding-box regions are not recommended for hydrologic coherence ([@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-sbm-clip](bibliography.md#^hydromt-wflow-sbm-clip)).

## Projection

The built model inherits CRS from the hydrography source. The plugin does not reproject inside `setup_basemaps`. To target a non-default CRS, reproject the hydrography upstream and add it to the catalog at the desired CRS [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).

## Partial writes (update YAML)

By default an update writes all model components at the end. To skip a full rewrite, name component-write entries explicitly: `forcing.write`, `staticmaps.write`, `config.write`. Almost every `setup_*` touches the TOML; leaving `config.write` out is the common cause of silent TOML/staticmaps drift [@hydromt-wflow-sbm-update](bibliography.md#^hydromt-wflow-sbm-update).

## Failure modes — symptom to cause

| Symptom | Likely cause |
|---|---|
| `KeyError` or "data source not found" at a `setup_*` step | Catalog missing the source name the plugin reaches for (e.g., `merit_hydro`, `globcover`). See `data-catalog.md`. |
| Built model CRS unexpected | Hydrography source has that CRS; `setup_basemaps` did not reproject. |
| Sediment build fails on missing maps | SBM not built first; build SBM, then `hydromt update wflow_sediment <sbm-root>`. |
| `wflow_sbm.toml` and `staticmaps.nc` disagree after an update | `config.write` not paired with the touched setup step. |
| Dependency error at a `setup_*` step (e.g., `setup_lulcmaps_with_paddy` before soil) | Step order violates the "Required Setup Method" table; reorder. |
| `WflowModel` AttributeError on v1 install | Class renamed; use `WflowSbmModel`. |
| Numbered-section YAML rejected | v0.x format; rewrite as `modeltype`/`global`/`steps`. |

Source anchors: SBM method/build/update docs and the migration guide ([@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods); [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build); [@hydromt-wflow-sbm-update](bibliography.md#^hydromt-wflow-sbm-update); [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide)).

See also `wflow/references/hydromt-wflow-1x-gotchas.md` for calendar trap, `dir_output` default, and outlet-renaming details that survive into build/update conversations.

## What is out of scope here

- TOML semantics beyond what `setup_config` writes — `wflow` owns Wflow.jl TOML review.
- Generic workflow YAML mechanics shared across HydroMT plugins — `hydromt`.
- Catalog schema in the abstract — `hydromt` and `data-catalog.md`.
