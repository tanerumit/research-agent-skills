---
name: python-geospatial
description: >
  Use when Python touches climate or hydrology spatial data.
  Trigger when NetCDF/Zarr, rasters, vectors, CRS, calendars, units,
  xarray/rioxarray/geopandas/rasterio/dask, regridding, masking, clipping, or
  aggregation are involved.
  Invoke when spatial outputs need domain checks.
theme: climate-geospatial
version: v0.1.1
---

# Climate Geospatial Python

## Scope

Domain rules for Python workflows that manipulate climate, hydrology, raster, vector, gridded, or spatiotemporal datasets. Use it alongside `python-discipline`; this skill adds coordinate, grid, CRS, unit, format, calendar, and scalable-array checks.

## Non-Goals

- Use `python-discipline` for general Python style, testing, import hygiene, and refactoring choices.
- Use `cartographic-figures` for map design: projection choice for a figure, map furniture, layer hierarchy, and terrain representation. This skill owns the data; that one owns the map.
- Use the `geospatial-data-analyst` role when the task needs a delegated spatial analysis deliverable rather than guidance for direct coding.
- Use the `model-validator` role when the primary job is validation design, bias diagnosis, or performance evidence.
- Use climate-projection or hydrological-modeling guidance when the core task is scenario construction or model execution rather than data handling.
- Treat the role/skill boundary as delegation versus rules: roles own a deliverable; this skill supplies coding and data-handling checks.

Draft skill for Python work on climate and hydrological spatial data. Use it alongside `python-discipline`; this skill adds domain rules for coordinates, grids, units, file formats, and scalable array workflows.

## When to use

- Reading, writing, clipping, reprojecting, resampling, masking, or aggregating raster/vector data.
- Working with NetCDF, Zarr, GeoTIFF, shapefiles, GeoPackage, Parquet, STAC, or cloud-optimized geospatial formats.
- Using `xarray`, `rioxarray`, `rasterio`, `geopandas`, `pyproj`, `shapely`, `dask`, `xesmf`, `cf-xarray`, or `intake`.
- Combining climate model output, reanalysis, observations, catchments, administrative areas, or model grids.
- Debugging CRS mismatch, upside-down rasters, shifted grids, unit errors, nodata handling, calendar issues, or memory blowups.

## Operating rules

1. Inspect metadata before transforming data: CRS, bounds, resolution, dimensions, chunking, calendar, units, nodata, encoding, and coordinate names.
2. Preserve geospatial meaning explicitly. A successful array operation that drops CRS, transform, calendar, or units is not a complete result.
3. Prefer labeled operations (`xarray`, `geopandas`) over positional NumPy operations when coordinates matter.
4. Reproject vector data to raster CRS for extraction; regrid rasters only when the analysis requires a new grid.
5. Treat nodata, masks, `NaN`, scale factors, and offsets as first-class data contracts.
6. Keep global data lazy with `dask` until the operation genuinely needs materialization.

## Format choices

| Need | Default |
|---|---|
| Multi-dimensional climate arrays | NetCDF for interchange; Zarr for cloud/lazy workflows |
| Single raster outputs | Cloud-optimized GeoTIFF when GIS compatibility matters |
| Vector boundaries | GeoPackage or GeoParquet; avoid shapefile unless required |
| Tabular zonal outputs | Parquet or CSV plus units metadata |
| Cataloged remote data | STAC or Intake catalog |

## Required checks

- CRS is known for every spatial object; fail rather than guessing silently.
- Longitude convention is explicit (`-180..180` vs `0..360`) before spatial joins or clipping.
- Time calendar is explicit for climate model data (`standard`, `gregorian`, `noleap`, `360_day`).
- Units are checked before aggregation, especially precipitation rate vs depth and temperature K vs degC.
- Area weighting is used for gridded spatial averages unless every cell has identical area in the analysis CRS.
- Output extent, resolution, dimensions, and coordinate order are verified after reprojection or clipping.

## Common patterns

```python
import xarray as xr

ds = xr.open_zarr("data/climate.zarr", chunks={"time": 365})
pr = ds["pr"]

if pr.attrs.get("units") in {"kg m-2 s-1", "mm s-1"}:
    pr_daily = pr * 86400
    pr_daily.attrs["units"] = "mm day-1"
else:
    raise ValueError(f"Unexpected precipitation units: {pr.attrs.get('units')}")
```

Use explicit unit conversion rather than naming a variable `*_daily` and trusting the upstream file.

## Common mistakes

- Assuming EPSG:4326 means equal-area calculations are safe. It does not.
- Clipping `0..360` longitude data with `-180..180` polygons without normalizing longitudes.
- Running `.values`, `.compute()`, or `.load()` early on global arrays and losing lazy execution.
- Averaging grid cells without weights on a latitude-longitude grid.
- Writing NetCDF/Zarr outputs without preserving units, calendar, encoding, or meaningful variable names.

## Verification

- Print or assert CRS, bounds, resolution, dimensions, units, and calendar before and after transformation.
- Plot a small sanity map or compare bounds numerically for any reprojection, clip, or regrid.
- For pipelines, add smoke tests on a tiny spatial/time subset.
- For memory-sensitive workflows, test with lazy chunks and confirm the graph builds before computing.
- Report any skipped spatial, temporal, unit, or memory checks and the residual risk.

## Output

- Report CRS, bounds, resolution, dimensions, units, calendar, and nodata assumptions that affected the result.
- State whether outputs preserve spatial metadata and whether aggregation used appropriate weighting.
- Hand off model-quality interpretation to `model-validator` and broader analysis delivery to the `geospatial-data-analyst` role.

## References

- `references/spatial-data-checks.md` for required metadata checks, format choices, and common failure modes.
- `python-discipline` for Python style, testing, and validation discipline.
- `time-series` when the temporal structure is central to the analysis.
- `weathergenr` when generating climate or hydrological ensembles.
