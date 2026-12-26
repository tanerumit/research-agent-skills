---
name: wflow
description: >
  Use for Wflow.jl technical questions, manual navigation, process concepts, model types, routing and floodplain options, switchable processes, and the meaning of calibration parameters. Also use for engine configuration, forcing, restart, ensemble and runtime diagnosis. HydroMT owns model builds and hydrologic-modeling owns calibration design.
theme: modeling
version: v0.2.0
---

# Wflow

## Scope

Explain Wflow process formulations and configuration choices, trace calibration parameters into model inputs, and configure, execute and diagnose Wflow.jl runs. For technical questions, start with [processes, options and calibration parameters](references/processes-and-parameters.md). Identify the relevant engine release and model type, then cite the matching manual chapter. For operational work, follow First Moves below.

## Non-Goals

- Use `hydromt` for building or updating Wflow model inputs from a catalog (`WflowSbmModel` / `WflowSedimentModel`, `hydromt build wflow_sbm`) and for generic catalog and plugin mechanics; its Wflow plugin reference carries the plugin rules.
- Use `hydrologic-modeling` for observed-vs-simulated performance metrics and plausibility.
- Use `python-geospatial` for low-level NetCDF, CRS, grid, and calendar checks.
- Use `snakemake` for general DAG mechanics outside Wflow-specific rules.
- Use `scientific-workflows` for fixture design, provenance, and source/output separation.

## When To Use

- Editing or reviewing `wflow_sbm.toml` or generated Wflow model folders.
- Running Wflow through Julia, Snakemake, Docker, or local scripts.
- Debugging missing forcing, staticmaps, staticgeoms, states, or outputs.
- Checking whether HydroMT-generated inputs are ready for simulation.
- Interpreting `output.csv`, `outstates.nc`, and Wflow logs.

## First moves for execution or debugging

1. Locate the TOML: resolve relative `dir_input` / `dir_output` from its directory, then resolve input and output child paths under their respective anchors (see `references/toml-structure.md`).
2. Inventory forcing files, staticmaps, and staticgeoms — the TOML references must match files on disk.
3. If TOML, forcing, or staticmaps changed, run a short smoke run before any full or ensemble run.

## Host project integration

Inspect the project's runner, model root, generated paths, installed Wflow and HydroMT plugin versions, and workflow resource declarations. Derive Julia thread count from the runner; do not hardcode a second value. A `hydrology_model/run_*/` layout and a post-build staticmap patch script are project-specific examples, not Wflow requirements. Reproduce needed patches through their owning build configuration or an explicit, documented operation. A successful HydroMT build still needs Wflow input checks and an engine smoke run.

## Model Contract

For a run or configuration change, identify the following.

- Model root and run directory.
- TOML config path passed to `Wflow.run()`.
- Static map file (`staticmaps.nc`) and static geometry directory (`staticgeoms/`).
- Forcing files: variable names, units, time axis, calendar, grid alignment.
- Output paths and variables required by downstream rules.
- Thread count and runtime environment.

## Rules

- Use the TOML section taxonomy in `references/toml-structure.md` when reviewing or editing a `wflow_sbm.toml`; keep paths consistent with the HydroMT-produced layout.
- Verify forcing is right-labelled — a timestamp marks the **end** of the accumulation interval, so daily P at `2023-06-15T00:00:00` covers `2023-06-14T00:00:00 → 2023-06-15T00:00:00`. Chunk the forcing netCDF with `chunksize = 1` along time, and use cyclic-data lengths 12 / 365 / 366 (cyclic uses the current-step DOY, not a right-labelled value). Source: [@wflow-settings-file](references/bibliography.md#^wflow-settings-file).
- Check warm-vs-cold initialization explicitly: a warm run requires `cold_start__flag = false` in `[model]` **and** a `[state]` block with `path_input` pointing at a readable input-state netCDF (`instates.nc`), plus a `[state.variables]` mapping. Each realization must resolve its intended input/output state files using the host project layout. See the `[state]` row in `references/toml-structure.md`.
- Verify forcing grid alignment with the model grid before debugging hydrological behavior.
- Never hand-edit generated staticmaps without documenting the source operation.
- Run a smoke test on TOML, forcing, or staticmaps changes before full ensemble runs.
- Set thread count once — `-t N` on the Julia command line for `julia -e 'using Wflow; Wflow.run()'`, **or** `JULIA_NUM_THREADS` for `wflow_cli` (the compiled CLI ignores `-t`). Treat multi-threading as **experimental** upstream (Wflow.jl#139): start single-threaded during model setup, confirm `nthreads() = N` in the log before relying on threads, and preserve thread declarations from the workflow layer rather than hardcoding in multiple places. See the matching chapter in the [technical guide](references/processes-and-parameters.md).
- Check the active land, river and subsurface routing schemes before interpreting results. Use [processes and parameters](references/processes-and-parameters.md) for supported alternatives, required inputs and diagnostics.
- Treat Wflow logs as first-class outputs when diagnosing failures; the `[logging]` block in the TOML (see `references/toml-structure.md`) controls `loglevel`, `silent`, and `path_log`.
- Report whether validation covered file existence, runtime execution, or hydrological plausibility.

## Common Failure Modes

| Symptom | Most likely cause |
|---|---|
| Missing forcing error | TOML-relative input anchor or child path mismatch |
| Empty or constant output | Forcing variable name or unit mismatch; or a forcing variable placed in `[input.static]` instead of `[input.forcing]` (see `references/toml-structure.md`) |
| Off-by-one-step bias in simulated discharge | Forcing left-labelled instead of right-labelled (see the forcing rule above) |
| Warm-start ignored — model starts cold | `cold_start__flag` left as `true` in `[model]`, or set in the wrong section (see `references/toml-structure.md`) |
| Grid or dimension error | Staticmaps and forcing on different grids/CRS |
| Julia package error | Wrong active environment or container |
| Downstream Snakemake miss | Declared output path differs from actual Wflow output path |
| Initialization appears stalled | Compare the last log event, process activity, installed versions and first-run compilation with the [reported Julia case](references/julia-version-pin.md). |
| `TypeError: cannot compare cftime.DatetimeNoLeap and datetime.datetime` at `forcing.write()` | noleap-calendar forcing — see `references/hydromt-wflow-1x-gotchas.md` |
| Snakemake "missing output" after Wflow.jl reports success | `dir_output` writes to `run_default/` subdir — see `references/hydromt-wflow-1x-gotchas.md` |

## References

- Editing or reviewing a `wflow_sbm.toml`, or designing a climate-stress experiment through in-TOML `scale`, `offset` or fixed-forcing overrides: `references/toml-structure.md`
- Answering a technical question about a formulation, setting, parameter unit, or manual chapter: [Processes, options and calibration parameters](references/processes-and-parameters.md)
- Accepting a smoke run, or checking a restart, water balance, or ensemble: [Engine run checks](references/run-checks.md)
- Diagnosing a run that appears stalled at initialization: [Julia troubleshooting](references/julia-version-pin.md)
- Checking hydromt_wflow 1.x forcing or output, including calendars, `dir_output`, outlet headers, and forcing variable names: `references/hydromt-wflow-1x-gotchas.md`
- Resolving a citation to its Wflow documentation page: `references/bibliography.md`

## Verification

- Resolve relative `dir_input` / `dir_output` against the TOML directory and check child input/output paths against the appropriate anchor, independently of the shell/runner working directory.
- Check forcing files, staticmaps, staticgeoms, variable names, units, time axis, calendar, and grid alignment before full runs.
- Verify `cold_start__flag` matches the intended initialization mode and, for warm runs, that `[state].path_input` resolves to a readable `instates.nc`.
- Apply the [engine run checks](references/run-checks.md) to the changed workflow. For a technical explanation, verify the cited option or parameter against its release and model type.
- Inspect Wflow logs (`nthreads() = N` line, any warnings) and declared output paths when diagnosing failures.
- Report skipped smoke runs, environment/version uncertainty, forcing gaps, and residual risk.

## Output

- For a technical question, answer the mechanism or option directly and cite the release-specific manual chapter. For a run, report the TOML, run directory, inputs checked, invocation, smoke output and remaining uncertainty.
- Separate Wflow execution issues from HydroMT build/update and hydrological validation.
