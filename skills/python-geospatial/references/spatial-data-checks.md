# Spatial Data Checks

## Metadata To Inspect

- CRS, bounds, resolution, dimensions, chunking, calendar, units, nodata, encoding, and coordinate names.
- Longitude convention before spatial joins or clipping.
- Time calendar before grouping climate model data.
- Units before aggregation, especially precipitation rate versus depth and temperature Kelvin versus Celsius.

## Format Defaults

| Need | Default |
|---|---|
| Multi-dimensional climate arrays | NetCDF for interchange; Zarr for cloud/lazy workflows |
| Single raster outputs | Cloud-optimized GeoTIFF when GIS compatibility matters |
| Vector boundaries | GeoPackage or GeoParquet; avoid shapefile unless required |
| Tabular zonal outputs | Parquet or CSV plus units metadata |
| Cataloged remote data | STAC or Intake catalog |

## Common Mistakes

- Treating EPSG:4326 as equal-area.
- Clipping `0..360` longitude data with `-180..180` polygons without normalization.
- Calling `.values`, `.compute()`, or `.load()` too early on global arrays.
- Averaging latitude-longitude grid cells without area weighting.
- Writing outputs without CRS, transform, units, calendar, encoding, or meaningful variable names.
