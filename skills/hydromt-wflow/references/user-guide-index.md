# User Guide Index

Router for the online `hydromt_wflow` user guide. One-line gloss per chapter. Load this first when orienting on the plugin; load topic-specific references afterward.

## Chapter map

- User guide intro — what HydroMT-Wflow is, scope, the SBM/Sediment split, where it sits relative to `hydromt` and Wflow.jl [@hydromt-wflow-user-guide](bibliography.md#^hydromt-wflow-user-guide).
- SBM model methods and components — the SBM `setup_*` method catalogue, grouped by concern (configuration, topography, reservoirs, landuse, soil, demand, forcing, states, output). Anchor for `sbm-methods.md` [@hydromt-wflow-sbm-methods](bibliography.md#^hydromt-wflow-sbm-methods).
- SBM building a model — SBM build CLI, the workflow YAML shape, the `setup_basemaps` / `setup_rivers` ordering anchor [@hydromt-wflow-sbm-build](bibliography.md#^hydromt-wflow-sbm-build).
- SBM updating a model — SBM update YAML; partial writes; TOML/staticmaps drift [@hydromt-wflow-sbm-update](bibliography.md#^hydromt-wflow-sbm-update).
- SBM clipping a model — SBM clip step; `clip_states`/`clip_forcing`; region kind guidance [@hydromt-wflow-sbm-clip](bibliography.md#^hydromt-wflow-sbm-clip).
- Sediment model methods and components — `WflowSedimentModel` `setup_*` method catalogue; differences from SBM. Anchor for `sediment-methods.md` [@hydromt-wflow-sediment-methods](bibliography.md#^hydromt-wflow-sediment-methods).
- Sediment building a model — Sediment build flow; the SBM-first prerequisite for adding sediment on top [@hydromt-wflow-sediment-build](bibliography.md#^hydromt-wflow-sediment-build).
- Sediment updating a model — Sediment update flow [@hydromt-wflow-sediment-update](bibliography.md#^hydromt-wflow-sediment-update).
- Sediment clipping a model — Sediment clip flow [@hydromt-wflow-sediment-clip](bibliography.md#^hydromt-wflow-sediment-clip).
- Pre and postprocessing and visualization — helpers around the plugin output bundle [@hydromt-wflow-process-analyze](bibliography.md#^hydromt-wflow-process-analyze).
- Migration guide — HydroMT 0.x to 1.x changes specific to the plugin (class rename `WflowModel` to `WflowSbmModel`, entry point `wflow` to `wflow_sbm`, YAML schema move, component access change). Anchor for v1-rename rules in `SKILL.md` [@hydromt-wflow-migration-guide](bibliography.md#^hydromt-wflow-migration-guide).

## Adjacent areas

- API pages — see `api-reference.md` and the online API reference [@hydromt-wflow-api](bibliography.md#^hydromt-wflow-api).
- README and changelog — see the GitHub repository and online changelog ([@hydromt-wflow-github](bibliography.md#^hydromt-wflow-github); [@hydromt-wflow-changelog](bibliography.md#^hydromt-wflow-changelog)).
- Getting started and installation — see the online getting-started docs [@hydromt-wflow-getting-started](bibliography.md#^hydromt-wflow-getting-started).
