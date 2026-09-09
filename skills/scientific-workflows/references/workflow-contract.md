# Workflow Contract

## Stage Contract

Every workflow stage should make these explicit:

- Inputs and their source of truth.
- Parameters and config files.
- Software environment and engine versions.
- Command or rule that produces outputs.
- Expected output files and schemas.
- Validation evidence.
- Provenance recorded next to outputs.

## Fixture Design

Good scientific fixtures are:

- Small enough for version control and CI.
- Structurally representative of coordinate systems, units, calendars, and missing-value conventions.
- Paired with expected output names or lightweight schema checks.
- Designed to catch interface regressions, not prove scientific validity.

## Review Checklist

- Confirm a fresh user can find the entrypoint and run the smallest config.
- Check whether the smallest test config avoids private or proprietary data.
- Keep machine-local paths in catalogs or environment variables, not hardcoded scripts.
- Keep generated outputs gitignored unless intentionally versioned.
- Exclude caches and workflow locks from source control.
- Make CI exercise parse, dry-run, or smoke-run behavior.
- Confirm committed results can be traced to config, environment, and code.
