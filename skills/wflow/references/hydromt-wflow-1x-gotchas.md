# hydromt_wflow 1.x — operational gotchas

Operational checks for hydromt_wflow 1.x forcing prep, runner config, and downstream validation. Resolve the generated files and configuration rather than inferring behavior from the version alone.

## Calendar trap — noleap forcing

hydromt_wflow 1.x's `_validate_timespan` runs at `forcing.write()` and compares the config's `time.starttime` (parsed as `datetime.datetime`) against `forcing.time.values`. If the forcing was produced by an R weather generator (`weathergenr`) or a noleap-calendar GCM, the time values are `cftime.DatetimeNoLeap` objects and the comparison errors:

```
TypeError: cannot compare cftime.DatetimeNoLeap(...) and datetime.datetime(...) (different calendars)
```

Resolve the installed HydroMT/Wflow versions and calendar support first. The exception does not authorize changing the scientific time axis. Retain the source calendar when supported; otherwise route conversion to `python-geospatial` and its `references/spatial-data-checks.md` calendar procedure.

Converting noleap timestamps to Gregorian datetime values leaves a missing February 29 in leap years; it is not a lossless regular-daily conversion. Choose a target calendar and explicit leap-day policy, then verify step durations, coverage, missing values, and precipitation accumulations across a leap year. Do not merely call `to_datetimeindex()` and relabel the TOML to silence the error.

After conversion, make the serialized NetCDF calendar and TOML `time.calendar` agree. This skill owns engine acceptance: confirm the configured forcing period and interval labels, then smoke-run Wflow over the affected calendar boundary. Report scientific conversion checks separately from successful engine execution.

## `dir_output` defaults to `run_default`

Resolve a relative `dir_output` from the TOML directory, then `output.csv.path` under that anchor. When `dir_output` defaults to `run_default`, a downstream rule expecting a CSV beside the TOML instead finds it in `run_default/`. To write beside the TOML, set `dir_output = "."` through its generator:

```python
mod.setup_config(data={
    "dir_output": ".",
    "output.csv.path": f"output_{climate_name}.csv",
    ...
})
```

Wflow.jl then writes `<toml-directory>/output_<climate_name>.csv`. Fix the TOML generator; changing the runner's working directory does not change this base. A clean Wflow run can still produce a Snakemake `MissingOutputException` when outputs land one directory deeper than declared.

## Outlet identities and output headers

Inspect the generated outlet map/geometry and the TOML output configuration together:

- `setup_outlets` stores an `outlets` geometry; verify its serialized path (commonly `staticgeoms/outlets.geojson`) when declaring workflow outputs.
- IDs match the subcatchment map when available; otherwise sequential `1..N` IDs are an expected fallback. They need not be noncontiguous. Follow the outlet-identity contract in `hydromt`'s Wflow plugin reference: reconcile generated map IDs, geometry IDs, observations, and output columns before scoring.
- CSV headers are configurable through `gauge_toml_header` (v1.1.0 default `river_q` for discharge). Read the generated TOML and actual CSV; do not assume `Q_gauges` or `Q_outlets` from the version.
- Preserve source identities. If a consumer requires remapping, retain an explicit source-to-consumer crosswalk and verify joins; never infer station identity from column order.

Source: [HydroMT-Wflow v1.1.0 `setup_outlets`](https://deltares.github.io/hydromt_wflow/v1.1.0/_modules/hydromt_wflow/wflow_base.html#WflowBaseModel.setup_outlets).

## Forcing variable naming via CSDMS Standard Names

`setup_gauges_and_outputs` in hydromt_wflow 1.x maps semantic Wflow variable names (`discharge`, `precipitation`, `actual_evapotranspiration`) to CSDMS Standard Names internally. If your project tracks its own list of Wflow output variables (e.g. a `wflow_outvars` config key), build a `WFLOW_VARS = {semantic: csdms_name}` map in the script that calls `setup_gauges_and_outputs` and translate before passing. Look up the canonical map in `hydromt_wflow.naming` and `hydromt_wflow.version_upgrade`.

The semantic strings that worked in 0.x silently produce no outputs in 1.x — there's no error, the output.csv just doesn't have the columns you asked for.
