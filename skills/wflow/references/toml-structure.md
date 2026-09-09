# Wflow TOML section taxonomy

One-line semantics per section. Source: Wflow settings-file and additional-options docs ([@wflow-settings-file](bibliography.md#^wflow-settings-file); [@wflow-additional-options](bibliography.md#^wflow-additional-options)).

## Sections

| Section | Purpose |
|---|---|
| top-level | `dir_input`, `dir_output`, `fews_run__flag`; relative paths resolve against the TOML location (or `dir_input`/`dir_output` if set). |
| `[time]` | Optional. `calendar`, `starttime`, `endtime`, `timestepsecs`, `time_units`. Defaults pulled from the forcing netCDF; first forcing timestamp is state time. |
| `[logging]` | `silent`, `loglevel` (`"debug"` writes to log only, not terminal), `path_log`. |
| `[model]` | Process flags (`type`, `snow__flag`, `glacier__flag`, `reservoir__flag`), routing choices (`river_routing`, `land_routing` ∈ `"kinematic_wave"`/`"local_inertial"`), and **`cold_start__flag`** (default `true`). |
| `[state]` | Optional unless `cold_start__flag = false`. `path_input` (warm-start state file), `path_output` (write end-state file). Sub-table `[state.variables]` maps state-variable standard names to external netCDF names. |
| `[input]` | `path_forcing`, `path_static`, plus topology fields (drain direction, river/reservoir/subbasin masks, gauge maps). Three sub-tables sit inside: |
| `[input.forcing]` | Maps Wflow standard names → variable names in **forcing** netCDF. Time-varying meteorology. |
| `[input.static]` | Maps standard names → variable names in **static** netCDF. Time-invariant parameters and soil/vegetation maps. |
| `[input.cyclic]` | Maps standard names → variable names in the **static** netCDF, but for periodic parameters (LAI, monthly water demand) keyed on DOY or month. |
| `[output.netcdf_grid]` | Gridded output netCDF; `path`, optional `compressionlevel` (1 recommended); `[output.netcdf_grid.variables]` sub-table maps outputs. |
| `[output.netcdf_scalar]` | Scalar output at points or aggregated over masks; one entry per `[[output.netcdf_scalar.variable]]`. |
| `[output.csv]` | Per-column CSV output; `path`; each `[[output.csv.column]]` takes `header`, `parameter`, optional `reducer` (`mean`/`maximum`/`sum`/`only`/...) and `map`. Map-driven columns emit `header_id`. |

## Modify-parameters and fixed-forcing overrides

In-TOML overrides (no need to edit the static or forcing netCDFs):

- **Uniform value.** Replace a parameter map with a constant: `snowpack__degree_day_coefficient.value = 2.5`. Works in `[input.static]` and `[input.cyclic]`.
- **`scale` + `offset` transform.** Multiply then add before the model sees the field. Example for perturbed precipitation: `[input.forcing.atmosphere_water__precipitation_volume_flux]` with `netcdf_variable_name = "P"`, `scale = 1.5`, `offset = 0.5`. Supports per-layer lists for layered fields (e.g. `scale = [2.0, 1.5]`, `layer = [1, 2]`).
- **Fixed forcing value.** Set a forcing variable to a constant: `atmosphere_air__temperature.value = 10` inside `[input.forcing]`.

These overrides leave a paper trail in the TOML and are the canonical mechanism for climate-stress perturbations [@wflow-settings-file](bibliography.md#^wflow-settings-file).

## Common section-placement traps

- Putting a **forcing** variable in `[input.static]` (or vice versa) — model reads from the wrong file and the mapping silently does nothing.
- Setting `cold_start__flag` in `[state]` instead of `[model]` — flag is ignored; cold start is used; `[state.path_input]` is never read.
- Setting `dir_output` and forgetting it nests outputs one directory deeper than downstream Snakemake rules expect (see `references/hydromt-wflow-1x-gotchas.md`).
