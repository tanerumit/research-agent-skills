# hydromt 0.x → 1.x — API gotchas

The 0.x → 1.x jump is a major breaking change, not a refresh. If you inherit a workflow written against 0.x and an upgraded env, expect failures at the points below.

## Surface changes

| Surface | 0.x | 1.x |
|---|---|---|
| Source lookup | `dc[name]` (subscriptable) | `dc.to_dict()[name]` or `dc.get_source(name)` |
| Model classes | `WflowModel` | `WflowSbmModel` (and the CLI is `hydromt build wflow_sbm`, not `wflow`) |
| Read access | `mod.results`, `mod.staticmaps` (dict-like) | Component API: `mod.staticmaps.data`, `mod.forcing.data`, `mod.config`, `mod.output_csv.read()` / `.data` |
| Staticmaps write | `mod.write()` flushes | `mod.write()` writes to a `staticmaps_<hash>.nc` temp file; the rename to canonical happens in `mod.close()` — forgetting `close()` leaves stale staticmaps and silent runtime errors downstream |
| `setup_constant_pars` | accepts short names (`Cfmax`, `KsatHorFrac`, `TT`) | requires CSDMS Standard Names (`snowpack__degree_day_coefficient`, `subsurface_water__horizontal_to_vertical_saturated_hydraulic_conductivity_ratio`, etc.); short names error |
| Time argument | `time_tuple=(t0, t1)` | `time_range=(t0, t1)` |
| Forcing temp helper | `from hydromt.workflows.forcing import temp` | `from hydromt.model.processes.meteo import temp` |

## Silent landmines

- **`to_dict` / `to_yml` strips `driver.options.preprocess`.** Round-tripping a catalog through `DataCatalog().from_dict(...).to_yml(path)` loses the preprocess hook even though `from_dict` preserves it on read. If your sources rely on `harmonise_dims` / `round_latlon` / etc., bypass `to_yml` and dump the dict yourself with `yaml.safe_dump`.
- **`Path(fn, resolve_path=True)` is a no-op.** `pathlib.Path` silently ignores unknown kwargs; legacy hydromt 0.x code patterns may have this latent bug. Use `Path(fn).resolve()`. Under 1.x's `meta.root` resolver, relative-from-cwd paths get prepended with the catalog root and produce doubled-up file-not-found errors that look like missing-data bugs.

## Performance pattern — eager `.load()` on remote sources

`get_rasterdataset` returns a lazy dask graph; downstream operations (stats, write) re-execute the graph each time. For remote zarr / CMIP6 / COG sources fetched over the network, the re-execution cost dominates. After the catalog read and any spatial slice, call `.load()` to materialize once:

```python
ds = data_catalog.get_rasterdataset(name, geom=region, time_range=(t0, t1))
ds = ds.load()  # one network fetch instead of N
```

In one observed run this cut a per-source CMIP6 fetch from ~5.5 hours to ~16 minutes. Don't `.load()` for sources you only sample from sparsely; the win shows up when you compute summary stats over the whole array.

## CSDMS Standard Names — `setup_constant_pars` quick map

Common short → CSDMS translations (look up the rest in `hydromt_wflow.naming` and `hydromt_wflow.version_upgrade`):

| short | CSDMS Standard Name |
|---|---|
| `KsatHorFrac` | `subsurface_water__horizontal_to_vertical_saturated_hydraulic_conductivity_ratio` |
| `Cfmax` | `snowpack__degree_day_coefficient` |
| `WHC` | `snowpack__liquid_water_holding_capacity` |
| `TT` | `atmosphere_air__snowfall_temperature_threshold` |
| `TTI` | `atmosphere_air__snowfall_temperature_interval` |
| `TTM` | `snowpack__melting_temperature_threshold` |
| `G_Cfmax` | `glacier_ice__degree_day_coefficient` |
| `MaxLeakage` | `soil_water_saturated_zone_bottom__max_leakage_volume_flux` |
| `InfiltCapPath` | `compacted_soil_surface_water__infiltration_capacity` |
| `InfiltCapSoil` | (deprecated in 1.x — drop) |
