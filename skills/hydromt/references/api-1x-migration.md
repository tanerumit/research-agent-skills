# hydromt 0.x → 1.x — API gotchas

The 0.x → 1.x jump is a major breaking change, not a refresh. If you inherit a workflow written against 0.x and an upgraded env, expect failures at the points below.

## Surface changes

| Surface | 0.x | 1.x |
|---|---|---|
| Source lookup | `dc[name]` (subscriptable) | `dc.to_dict()[name]` or `dc.get_source(name)` |
| Time argument | `time_tuple=(t0, t1)` | `time_range=(t0, t1)` |
| Forcing temp helper | `from hydromt.workflows.forcing import temp` | `from hydromt.model.processes.meteo import temp` |

For each installed model plugin, inspect its entry point, supported setup methods, component names and write lifecycle before porting callers. For Wflow classes, naming and write checks, use the [plugin migration notes](wflow-api-reference.md#migration-helpers).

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
