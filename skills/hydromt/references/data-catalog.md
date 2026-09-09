# Data catalogs

Use this when creating, migrating, validating, or debugging HydroMT data catalog entries.

## Core rules

- Provide explicit catalogs with `-d` / `--data` or Python `DataCatalog(data_libs=[...])`.
- Version predefined catalogs where possible, for example `deltares_data=v1.0.0`.
- Required catalog fields are `uri`, `data_type`, and `driver`; `metadata` is strongly recommended.
- Define CRS in `metadata` when it cannot be inferred from the file, especially CSV point data and some NetCDF sources.
- Keep credentials and machine-specific storage outside git; commit only portable catalog stubs and placement instructions.
- Use GeoPackage for large vector datasets when spatial indexing matters.

## HydroMT 1.x flow

Catalog entry to data object:

1. Data source resolves `uri`.
2. Driver loads raw data into xarray, geopandas, pandas, or another supported object.
3. Data adapter normalizes variable names, units, nodata, CRS, and slices.
4. Model or component method consumes the normalized data.

Keep heavy scientific transformations in workflow code, not hidden in catalog adapters.

## Schema reminders

| Need | Preferred place |
|---|---|
| Path or cloud object | `uri` |
| Reader backend | `driver.name` |
| Reader options | `driver.options` |
| CRS, nodata, provider, version | `metadata` |
| Rename/unit/nodata conversions | `data_adapter` |
| Tiled raster resolution | URI resolver or driver options |

For exact v0 to v1 translations, use `catalog-schema-v0-to-v1.md`.

## Validation

Run structural checks:

```bash
hydromt check -d ./path/to/data_catalog.yml -v
```

For migrated v0 catalogs:

```bash
hydromt check -d ./path/to/data_catalog.yml --format v0 --upgrade -v
```

Then smoke-test the actual entries used by the workflow with a small region/time slice. Confirm variable names, units, CRS, nodata, bounds, and temporal coverage before model-build debugging.

## Source docs

- HydroMT data catalog docs [@hydromt-data-catalog](bibliography.md#^hydromt-data-catalog).
- HydroMT migration guide [@hydromt-migration-guide](bibliography.md#^hydromt-migration-guide).
