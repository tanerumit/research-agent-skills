# HydroMT concepts

Use this when orienting a HydroMT task or deciding whether the issue belongs in HydroMT, a plugin, the data catalog, or the model engine.

## Role in a workflow

HydroMT automates the path from raw or cataloged data to a complete model instance ready to run or analyze. It reads and harmonizes data, calls model/plugin methods, writes model artifacts, and exposes the same workflow through CLI and Python APIs. The model engine run is downstream.

Primary CLI probes:

```bash
hydromt --help
hydromt --version
hydromt --models
hydromt --plugins
hydromt build --help
hydromt update --help
hydromt export --help
hydromt check --help
```

## Architecture

HydroMT has four working layers:

| Layer | Responsibility |
|---|---|
| Data catalog | Registry of named data sources and metadata |
| Data source | Resolves a URI and describes one readable dataset |
| Driver | Loads raw data into Python objects such as xarray, geopandas, or pandas |
| Data adapter | Standardizes names, units, nodata, CRS, and slices for HydroMT use |

Model classes are composed of model components such as config, geoms, tables, datasets, spatial datasets, grid, mesh, and vector components. Plugins add model-specific components, readers/writers, and workflows.

## Extension rules

- Define input data in catalog YAML and read it through the `DataCatalog`.
- Use a `DataAdapter` for lightweight standardization; avoid hiding project-specific processing inside catalog entries.
- Decorate public workflow methods with `@hydromt_step`.
- Keep `@hydromt_step` method arguments YAML-serializable: `str`, `int`, `float`, `bool`, `None`, `list`, and `dict`.
- Use `_fn` suffixes for arguments that may be catalog source names or file paths, and resolve them via `DataCatalog.get_<data_type>`.
- Register plugin model subclasses through `hydromt.models` entry points only when YAML/catalog/config integration needs discovery.
- Write unit and integration tests for custom model classes and components.

## Source docs

- HydroMT overview and architecture docs ([@hydromt-overview](bibliography.md#^hydromt-overview); [@hydromt-architecture](bibliography.md#^hydromt-architecture)).
- HydroMT model and workflow docs [@hydromt-models](bibliography.md#^hydromt-models).
