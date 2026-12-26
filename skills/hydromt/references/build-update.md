# Build and update workflows

Use this when authoring or reviewing HydroMT workflow YAML, build/update commands, region definitions, or scenario model folders.

## Workflow YAML contract

Modern HydroMT workflows are YAML files with three sections:

| Section | Purpose |
|---|---|
| `modeltype` | Model or plugin name, discoverable with `hydromt --models` |
| `global` | Initialization config such as data catalogs, plugin options, CRS, and components |
| `steps` | Ordered model or component method calls and arguments |

Use dot syntax for component methods in `steps`; omit the component name for model-level methods. HydroMT performs a hidden write step at the end unless explicit component writes are used for partial output or special write options.

## Build checklist

1. Choose the model/plugin and confirm it appears in `hydromt --models`.
2. Prepare explicit data catalog(s); do not rely on default `artifact_data` for real projects.
3. Define the region, CRS/resolution, period, scenarios, and required outputs in the workflow contract.
4. Validate the workflow and catalog before a long build.
5. Build into a clean output directory and inspect generated config paths and spatial products.

Common CLI shape:

```bash
hydromt build <modeltype> <model_root> -d <catalog.yml-or-name> -i <workflow.yml> -v
```

Example plugin shape:

```bash
hydromt build wflow_sbm ./path/to/wflow_model -d ./path/to/data_catalog.yml -i ./path/to/build_options.yml -v
```

## Update checklist

- Know whether the update mutates the existing model or writes a scenario copy.
- CLI updates are in-place by default; use `-o` to write to a new model root.
- Python updates use a readable/writable model mode such as `mode="r+"`.
- For a copied update in Python, read the model, set a new root with write mode, then run update steps.
- Before a scenario update, name the intervention, expected component variables and config keys, spatial or temporal footprint, and properties expected to remain fixed. Write the comparison scenario to a separate root. Reopen it from that root and confirm its config resolves to the intended inputs.
- For floodplain restoration, compare the affected parameter values inside the intervention footprint, check values outside it, and compare the routing grid if the intervention assumes fixed routing. Document any expected effects beyond the footprint. Compare model values and IDs so file rewrites alone cannot count as evidence of change.
- Keep baseline build config and scenario update config separate.

## Directory discipline

- Store authored workflow YAML and catalogs outside generated model folders.
- Write generated model artifacts to `results/`, `models/`, or a project-specific generated directory.
- Separate baseline and scenario model roots by directory and metadata.
- Record the exact command, workflow file, catalog file(s), HydroMT version, plugin versions, and environment lock file.

## Source docs

- HydroMT model and workflow docs [@hydromt-models](bibliography.md#^hydromt-models).
- HydroMT migration guide [@hydromt-migration-guide](bibliography.md#^hydromt-migration-guide).
