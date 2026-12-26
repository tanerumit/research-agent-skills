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

## Resampling and aggregation semantics

- Classify the quantity before choosing a method. Extensive cell totals need overlap-based redistribution that preserves totals over the shared domain. Intensive fields need appropriate interpolation or area-weighted means; use conservative remapping for flux densities when preserving area-integrated flux is required. Categorical codes need nearest-neighbour or a documented majority/area-fraction method, never numerical interpolation of class IDs.
- For zonal estimates, use actual cell areas and fractional polygon overlap when edge cells matter. State whether missing cells are excluded and weights renormalized over valid area, or whether insufficient coverage invalidates the result. Report coverage; missing precipitation is not zero precipitation.
- Check the invariant relevant to the operation: total mass/volume over a common footprint, a known constant field, or categorical membership. Account for changed masks and extents before comparing totals. Do not impose sum conservation on intensive temperature values.

## Calendar conversion

Retain the source calendar when the consumer supports it. Otherwise choose the target calendar and leap-day/360-day policy before conversion; date relabeling alone does not preserve time intervals. `CFTimeIndex.to_datetimeindex()` can change calendar interpretation and leave gaps (for example February 29 when converting noleap data to a Gregorian axis).

Use calendar-aware operations such as `Dataset.convert_calendar`, with an explicit `align_on` policy where 360-day calendars require it. Its default may drop dates; `missing` can insert a target-calendar grid with missing values, but does not invent meteorological observations. Choose and document whether inserted days remain missing, are reconstructed by an accepted method, or make the input unsuitable for this consumer. Avoid blanket zero fills.

Check monotonic unique timestamps, expected step durations and coverage across a leap-year boundary, missing values, and precipitation accumulation/flux integrals before and after conversion. Report changes due to dropped/inserted intervals separately from numerical error. Match the serialized calendar and consumer configuration only after the resulting data pass these checks.

API semantics: [CFTimeIndex.to_datetimeindex](https://docs.xarray.dev/en/stable/generated/xarray.CFTimeIndex.to_datetimeindex.html) and [Dataset.convert_calendar](https://docs.xarray.dev/en/stable/generated/xarray.Dataset.convert_calendar.html).
