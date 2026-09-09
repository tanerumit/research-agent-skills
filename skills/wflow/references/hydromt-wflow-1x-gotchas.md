# hydromt_wflow 1.x — operational gotchas

Four breaking changes in hydromt_wflow 1.x that bite forcing prep, runner config, and downstream validation. None of these are documented prominently upstream; all surface as runtime errors or silent missing data.

## Calendar trap — noleap forcing

hydromt_wflow 1.x's `_validate_timespan` runs at `forcing.write()` and compares the config's `time.starttime` (parsed as `datetime.datetime`) against `forcing.time.values`. If the forcing was produced by an R weather generator (`weathergenr`) or a noleap-calendar GCM, the time values are `cftime.DatetimeNoLeap` objects and the comparison errors:

```
TypeError: cannot compare cftime.DatetimeNoLeap(...) and datetime.datetime(...) (different calendars)
```

Fix in the downscale / forcing-prep script before write:

```python
forcing = mod.forcing.data
if hasattr(forcing.indexes["time"], "to_datetimeindex"):
    forcing["time"] = forcing.indexes["time"].to_datetimeindex(time_unit="ns")
# Then update the toml so wflow's calendar attr matches the netcdf
mod.setup_config(data={"time.calendar": "standard", ...})
```

noleap → standard drops Feb 29 (which doesn't exist in noleap anyway), so the conversion is lossless. The TOML's `time.calendar` must agree with the netcdf's calendar attr or Wflow.jl will warn or error.

## `dir_output` defaults to `run_default`

Wflow.jl writes outputs to `<wflow_root>/<dir_output>/<output.csv.path>` where `dir_output` defaults to `run_default`. If a downstream snakemake rule expects flat output paths (e.g. `output_rlz_1_cst_3.csv` directly under `run_climate_experiment/`, not under `run_climate_experiment/run_default/`), set `dir_output: "."` in the TOML — typically via the script that prepares per-realization TOMLs:

```python
mod.setup_config(data={
    "dir_output": ".",
    "output.csv.path": f"output_{climate_name}.csv",
    ...
})
```

Wflow.jl will write `<wflow_root>/output_<climate_name>.csv` instead. Fix in the *generator* of the TOML, not the runner — the runner only resolves what the TOML says. The symptom is a `MissingOutputException` from snakemake even though the wflow log shows a clean run; outputs landed one directory deeper than declared.

## Outlet naming change

Two breaking changes around outlets/gauges:

- `setup_outlets` writes to `staticgeoms/outlets.geojson`, not `staticgeoms/gauges.geojson`. Update snakemake rule outputs accordingly.
- Outlet station IDs in `output.csv` are now subcatchment IDs (e.g. `130000086`, `1`, `2`, ...). They are NOT contiguous `1..N` like in 0.x. The CSV column also renamed from `Q_gauges` to `Q_outlets`. Validation code that grepped for `Q_gauges` finds nothing; code that assumed `1..N` station numbering breaks. Either embrace the real subcatchment IDs or rebuild a `1..N` station index in the post-processing layer.

## Forcing variable naming via CSDMS Standard Names

`setup_gauges_and_outputs` in hydromt_wflow 1.x maps semantic Wflow variable names (`discharge`, `precipitation`, `actual_evapotranspiration`) to CSDMS Standard Names internally. If your project tracks its own list of Wflow output variables (e.g. a `wflow_outvars` config key), build a `WFLOW_VARS = {semantic: csdms_name}` map in the script that calls `setup_gauges_and_outputs` and translate before passing. Look up the canonical map in `hydromt_wflow.naming` and `hydromt_wflow.version_upgrade`.

The semantic strings that worked in 0.x silently produce no outputs in 1.x — there's no error, the output.csv just doesn't have the columns you asked for.
