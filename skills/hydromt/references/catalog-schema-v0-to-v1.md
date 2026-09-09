# Data catalog schema — v0 → v1 translation

hydromt 1.x uses a different YAML schema for data catalogs. v0 catalogs error or silently drop fields when read by 1.x. Migrate offline rather than relying on auto-conversion.

## Field-level remap

| v0 key | v1 location |
|---|---|
| `path` | `uri` |
| `meta` | `metadata` |
| `driver: <string>` | `driver: {name: <string>, options: {...}}` |
| `driver_kwargs` | `driver.options` |
| `kwargs` | `driver.options` |
| `unit_mult` / `unit_add` / `rename` | `data_adapter.unit_mult` / `data_adapter.unit_add` / `data_adapter.rename` |
| `filesystem` | `driver.filesystem` |
| `crs` (top-level) | `metadata.crs` |
| `alias: othername` | inline the aliased entry's contents — alias chains are not supported in 1.x |

## Driver-name remap

(data_type → v1 `driver.name`)

| v0 driver | data_type | v1 driver.name |
|---|---|---|
| `vector` | GeoDataFrame | `pyogrio` |
| `csv` / `xlsx` / `xls` / `parquet` | GeoDataFrame | `geodataframe_table` |
| `raster` | RasterDataset | `rasterio` |
| `raster_tindex` | RasterDataset | `rasterio` (with mosaic options) |
| `netcdf` | RasterDataset | `raster_xarray` |
| `netcdf` | GeoDataset | `geodataset_xarray` |
| `zarr` | RasterDataset | `raster_xarray` |

## Glob URIs without file extensions

For URIs that end in a glob with no extension (e.g. cloud zarr stores like `gs://cmip6/.../{variable}/*/*`), set `ext_override` under `driver.options` so the driver picks the right backend instead of erroring on the missing extension:

```yaml
cmip6_NOAA-GFDL/GFDL-ESM4_historical_r1i1p1f1:
  data_type: RasterDataset
  uri: gs://cmip6/CMIP6/CMIP/NOAA-GFDL/GFDL-ESM4/historical/r1i1p1f1/Amon/{variable}/*/*
  driver:
    name: raster_xarray
    filesystem: gs
    options:
      ext_override: .zarr
      consolidated: true
  ...
```

## Validating a migration

After rewriting a catalog:

1. `hydromt.DataCatalog(data_libs="catalog.yml")` should load without warnings.
2. `dc.to_dict()[name]` should return the source dict with the new schema (uri, driver-object, metadata).
3. A `dc.get_rasterdataset(name)` smoke-fetch on one small bounding box should complete without `NoDataException`.

## See also

`api-1x-migration.md` for the silent-landmine cases (`to_dict` strips `driver.options.preprocess`, `Path(fn, resolve_path=True)` is a no-op).
