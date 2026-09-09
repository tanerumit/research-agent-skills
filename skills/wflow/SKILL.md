---
name: wflow
description: >
  Use when configuring, running, or debugging Wflow.jl model runs. Trigger
  when wflow_sbm.toml, staticmaps, forcing NetCDFs, cold_start__flag,
  instates.nc, [state] block, scale/offset overrides, or
  hydrology_model/run_* folders are involved. Invoke when reviewing a TOML
  before a full or ensemble run.
theme: modeling
version: v0.2.0
---

# Wflow

## Scope

Operational guidance for Wflow.jl model execution: TOML paths, HydroMT-generated model folders, forcing/static maps/geometries, Julia invocation, Snakemake Wflow rules, smoke runs, logs, and runtime artifacts.

## Non-Goals

- Use `hydromt-wflow` for building or updating Wflow model inputs from a catalog (`WflowSbmModel` / `WflowSedimentModel`, `hydromt build wflow_sbm`); `hydromt` owns generic catalog and plugin mechanics.
- Use `hydro-model-validation` for observed-vs-simulated performance metrics and plausibility.
- Use `python-geospatial` for low-level NetCDF, CRS, grid, and calendar checks.
- Use `snakemake` for general DAG mechanics outside Wflow-specific rules.
- Treat the role/skill boundary as execution rules versus assessment deliverable: this skill covers Wflow mechanics.

Operational guidance for Wflow.jl model execution. Use with `hydromt` for build/update steps, `python-geospatial` for NetCDF/grid checks, and `snakemake` when invoked from a DAG.

## When To Use

- Editing or reviewing `wflow_sbm.toml` or generated Wflow model folders.
- Running Wflow through Julia, Snakemake, Docker, or local scripts.
- Debugging missing forcing, staticmaps, staticgeoms, states, or outputs.
- Checking whether HydroMT-generated inputs are ready for simulation.
- Interpreting `output.csv`, `outstates.nc`, and Wflow logs.

## Skip When

- Computing performance metrics or comparing simulated vs observed flows → use `hydro-model-validation`.
- Designing fixtures, provenance, or source/output separation → use `scientific-workflows`.
- Building the model from scratch via `hydromt build wflow` -> use `hydromt`.

## First Moves

1. Locate the TOML and confirm `dir_input` / `dir_output` resolve relative to the run directory.
2. Inventory forcing files, staticmaps, and staticgeoms — the TOML references must match files on disk.
3. If TOML, forcing, or staticmaps changed, run a short smoke run before any full or ensemble run.

## Repo Pattern

Wflow is invoked from Snakemake `shell:` directives as:

```
julia --threads 4 -e "using Wflow; Wflow.run()" <toml>
```

Model artifacts live under `<project_dir>/hydrology_model/` with run outputs in `run_*/`. After `hydromt build wflow`, staticmaps are patched by `src/setup_reservoirs_lakes_glaciers.py` (a "temporary hydromt fix" — flagged in the file). A successful HydroMT build is **not** a successful Wflow run.

## Model Contract

Identify before changing anything:

- Model root and run directory.
- TOML config path passed to `Wflow.run()`.
- Static map file (`staticmaps.nc`) and static geometry directory (`staticgeoms/`).
- Forcing files: variable names, units, time axis, calendar, grid alignment.
- Output paths and variables required by downstream rules.
- Thread count and runtime environment.

## Rules

- Use the TOML section taxonomy in `references/toml-structure.md` when reviewing or editing a `wflow_sbm.toml`; keep paths consistent with the HydroMT-produced layout.
- Verify forcing is right-labelled — a timestamp marks the **end** of the accumulation interval, so daily P at `2023-06-15T00:00:00` covers `2023-06-14T00:00:00 → 2023-06-15T00:00:00`. Chunk the forcing netCDF with `chunksize = 1` along time, and use cyclic-data lengths 12 / 365 / 366 (cyclic uses the current-step DOY, not a right-labelled value). Cite `references/toml-structure.md` and [@wflow-settings-file](references/bibliography.md#^wflow-settings-file).
- Check warm-vs-cold initialization explicitly: a warm run requires `cold_start__flag = false` in `[model]` **and** a `[state]` block with `path_input` pointing at a readable input-state netCDF (`instates.nc`), plus a `[state.variables]` mapping. In project repos, each `<project_dir>/hydrology_model/run_*/` realization carries its own per-realization input/output state files following this same upstream contract. Cite [@wflow-additional-options](references/bibliography.md#^wflow-additional-options).
- Verify forcing grid alignment with the model grid before debugging hydrological behavior.
- Never hand-edit generated staticmaps without documenting the source operation.
- Run a smoke test on TOML, forcing, or staticmaps changes before full ensemble runs.
- Set thread count once — `-t N` on the Julia command line for `julia -e 'using Wflow; Wflow.run()'`, **or** `JULIA_NUM_THREADS` for `wflow_cli` (the compiled CLI ignores `-t`). Treat multi-threading as **experimental** upstream (Wflow.jl#139): start single-threaded during model setup, confirm `nthreads() = N` in the log before relying on threads, and preserve thread declarations from the workflow layer rather than hardcoding in multiple places. Cite [@wflow-additional-options](references/bibliography.md#^wflow-additional-options).
- Read routing flags before interpreting outputs: `river_routing` and `land_routing` ∈ `"kinematic_wave"` / `"local_inertial"` set the dynamics, and the floodplain dimensionality is tied to that pair — 1D floodplains require `river_routing = "local_inertial"` with `land_routing = "kinematic_wave"`; 2D floodplains require both `"local_inertial"`. Sharp undamped peaks under kinematic wave or damped peaks with backwater under local-inertial are model design, not bugs. Cite [@wflow-local-inertial](references/bibliography.md#^wflow-local-inertial).
- Treat Wflow logs as first-class outputs when diagnosing failures; the `[logging]` block in the TOML (see `references/toml-structure.md`) controls `loglevel`, `silent`, and `path_log`.
- Report whether validation covered file existence, runtime execution, or hydrological plausibility.

## Common Failure Modes

| Symptom | Most likely cause |
|---|---|
| Missing forcing error | TOML path mismatch with run-directory layout |
| Empty or constant output | Forcing variable name or unit mismatch; or a forcing variable placed in `[input.static]` instead of `[input.forcing]` (see `references/toml-structure.md`) |
| Off-by-one-step bias in simulated discharge | Forcing left-labelled instead of right-labelled (see ch 2 anchor in rule 2) |
| Warm-start ignored — model starts cold | `cold_start__flag` left as `true` in `[model]`, or set in the wrong section (see `references/toml-structure.md`) |
| Grid or dimension error | Staticmaps and forcing on different grids/CRS |
| Julia package error | Wrong active environment or container |
| Downstream Snakemake miss | Declared output path differs from actual Wflow output path |
| Init hangs at ~1 GB RAM with no error | Julia 1.12.x JIT bug under Wflow.jl 1.x — see `references/julia-version-pin.md` |
| `TypeError: cannot compare cftime.DatetimeNoLeap and datetime.datetime` at `forcing.write()` | noleap-calendar forcing — see `references/hydromt-wflow-1x-gotchas.md` |
| Snakemake "missing output" after Wflow.jl reports success | `dir_output` writes to `run_default/` subdir — see `references/hydromt-wflow-1x-gotchas.md` |

## References

- `references/toml-structure.md` — TOML section taxonomy (`[time]`, `[logging]`, `[model]`, `[state]`, `[input.forcing]`/`[input.static]`/`[input.cyclic]`, `[output.*]`) with one-line semantics each; modify-parameters via `scale`/`offset` and fixed-forcing values. Load when editing or reviewing a `wflow_sbm.toml` or designing a climate-stress experiment via in-TOML overrides.
- `references/julia-version-pin.md` — why 1.11.7 is the safe Wflow.jl 1.x pin (Wflow.jl#884), juliaup setup, conda-forge Julia gap on Windows. Load when a run hangs at init with no error or when picking a Julia toolchain.
- `references/hydromt-wflow-1x-gotchas.md` — calendar trap (noleap → standard), `dir_output` default, outlet naming change (subcatchment IDs, `Q_gauges` → `Q_outlets`), forcing variable CSDMS map. Load when forcing prep or output-path validation against hydromt_wflow 1.x is in scope.
- `references/bibliography.md` — portable citation resolver for source-backed Wflow documentation anchors.

## Verification

- Confirm TOML `dir_input` and `dir_output` resolve relative to the run directory.
- Check forcing files, staticmaps, staticgeoms, variable names, units, time axis, calendar, and grid alignment before full runs.
- Verify `cold_start__flag` matches the intended initialization mode and, for warm runs, that `[state].path_input` resolves to a readable `instates.nc`.
- Run or request a short smoke run after TOML, forcing, or static map changes.
- Inspect Wflow logs (`nthreads() = N` line, any warnings) and declared output paths when diagnosing failures.
- Report skipped smoke runs, environment/version uncertainty, forcing gaps, and residual risk.

## Output

- State TOML path, run directory, forcing/static inputs checked, invocation method, smoke-run/log status, outputs, and remaining risk.
- Separate Wflow execution issues from HydroMT build/update and hydrological validation.
