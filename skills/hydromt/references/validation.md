# Validation and debugging

Use this when a HydroMT build/update succeeds but generated artifacts still need review, or when a downstream model engine fails.

## Build success is not validation

A successful HydroMT command means the workflow produced files. It does not prove the model is scientifically valid, numerically stable, or engine-ready.

## Review checklist

- Region polygon and generated grid/mesh/vector domain overlay correctly.
- Static maps have expected bounds, resolution, CRS, nodata, and value ranges.
- Static geoms/tables contain expected IDs, joins, and required columns.
- Forcing files have expected variable names, units, calendar, timezone, time range, and grid alignment.
- Resolve generated config paths by the actual engine's rules, including input/output anchors; check required inputs exist. Wflow resolves relative anchors from the TOML directory, not the shell cwd.
- Plugin-specific components wrote the files expected by the engine.
- Logs contain no ignored missing-data, CRS, nodata, or interpolation warnings.
- A short model-engine smoke run succeeds before full or ensemble runs.
- Baseline and scenario outputs are distinguishable by directory and metadata.

## Checks by operation

- **Build:** Trace one decision-relevant input through its catalog adapter and setup method into the reopened component. Choose a check that can detect a plausible wrong value. See the [catalog examples](data-catalog.md#validation).
- **Update:** Compare the reopened baseline and scenario against the expected change and invariants in the [update checklist](build-update.md#update-checklist).
- **Clip:** For a drainage model, check paths and contributing areas in the retained network. For Wflow, use the [connectivity check](wflow-model-building.md#projection).

## Debugging order

1. Catalog entry resolves and reads the expected data.
2. Workflow YAML parses and calls the intended model/component methods.
3. Region, CRS, resolution, and time period match the project contract.
4. Generated model artifacts exist and have plausible dimensions and values.
5. Engine config paths resolve under its documented base/anchor rules; defer to the engine skill.
6. Engine logs and outputs are inspected for runtime or scientific issues.

Do not tune model parameters or interpret model outputs before catalog, workflow, spatial alignment, and forcing checks pass.

## Provenance to archive

- Workflow YAML and data catalog file(s).
- Exact build/update commands.
- HydroMT version, plugin versions, and `hydromt --models` / `hydromt --plugins` output when relevant.
- Environment lock file.
- Output manifest or file inventory.
- Known manual edits, if any, and the reason they were not encoded in the workflow.
