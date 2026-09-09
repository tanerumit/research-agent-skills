# Fingerprint Policy

Load when designing a baseline manifest, authoring a `check_baseline`-style script, or judging whether an accepted output change was justified. `SKILL.md` § Numerical Baselines carries the decisions; this file carries the mechanics.

## Target scope

- Fingerprint only formal pipeline-end targets (`rule all` for Snakemake, equivalent end nodes for other engines).
- Skip intermediates, per-realization fan-outs, and anything wrapped in `temp()`. A regression that shifts a final aggregated statistic is the signal worth catching; intermediate drift adds no information beyond what aggregates already capture.
- Add at most one representative sample from a large fan-out (e.g. one realization of N), and only when interface drift in the fan-out path is a real concern. Default: skip.
- The manifest is checked into version control next to the pipeline's planning artifacts. It is the contract.

## Per-format fingerprinting

- **netCDF (`*.nc`).** Open with `xarray`. Drop volatile attributes — `history`, `creation_date`, `Conventions` version strings, software-version stamps, build/run timestamps — *before* fingerprinting. For each variable record `{shape, dtype, count_non_nan, min, max, mean, std}` rounded to a fixed number of significant figures (default 10). Serialize as sorted JSON; store both the JSON and a SHA256 of it for fast diffing.
- **CSV (`*.csv`).** Normalize line endings (`\r\n` → `\n`) and trim trailing whitespace, then SHA256 the bytes. CSVs are usually deterministic if you control the writer.
- **Plots (`*.png`, `*.jpg`, `*.svg`, `*.pdf`).** Record `{exists: true, size_bytes: <int>}`; on comparison accept any size within ±10%. Never byte-hash rendered figures — matplotlib, font, and anti-aliasing drift cause false positives, and plots are the weakest regression signal anyway.
- **JSON / YAML.** Parse, re-serialize sorted, then SHA256. Avoids whitespace and key-order drift.
- **Other binary formats (Parquet, Zarr, GeoTIFF, HDF5).** Use the format's native reader (pyarrow, xarray, rasterio, h5py), drop volatile metadata, fingerprint values via summary statistics per chunk or variable — same shape as netCDF.

## Tolerance policy

- *Same machine, same environment*: fingerprints must match exactly. A mismatch means the pipeline is genuinely nondeterministic — fix the unseeded RNG, threading nondeterminism, or order-dependent reduction before locking the manifest.
- *Across environment or library changes*: a numerical summary statistic may shift by less than `1e-9` relative — accept as numerical noise and update the manifest. Anything larger requires a written justification checked in alongside the manifest update.
- *Intentional output changes* (a corrected formula, a deliberate methodology fix): explicitly documented diff with rationale, manifest updated in the same commit.
- One tolerance per variable where sensitivities differ — a single global tolerance hides regressions in the stable variables.

## Update discipline

- Manifest updates are part of the merge that justifies them. Never silent, never opportunistic ("noticed the manifest was stale, re-recorded it").
- A diff note (e.g. `baseline-diffs-<change>.md`) accompanies every update beyond the same-machine identity check: which files and variables changed, which statistics, the justification, who approved.
- Each milestone or merge that touches outputs either preserves the manifest or updates it under these rules. No third path.

## Helper-script shape

Two subcommands, both required, both explicit, no fallback:

- `record` — walk the pipeline's end targets, compute fingerprints, write the manifest. Run on demand by a human, never as a side effect of `check`.
- `check` — recompute fingerprints from current outputs, diff against the committed manifest, exit non-zero on any mismatch. Print the offending file → variable → statistic so the failure narrows the search immediately. `check` never falls back to `record` when the manifest is missing — missing-manifest is a hard failure.

The script lives next to planning artifacts, not under `tests/`. It is a development gate, not a unit test — pytest runs in seconds, this can take minutes.

## Anti-patterns

- **Byte-hashing netCDF** — embedded timestamps and history attributes flip the hash on every rerun. Fingerprint values, not bytes.
- **Byte-hashing plots** — rendering drift, not data drift. Lock the data.
- **Storing reference netCDFs in git** — bulky, not diffable, needs LFS. Summary fingerprints in JSON are small, diffable, and human-readable on failure.
- **Tolerance on the same machine** — hides nondeterminism instead of surfacing it.
- **One global tolerance for the whole manifest** — hides regressions in stable variables.
- **Re-recording the manifest "to make CI green"** — silently accepts the regression. Justify, then update.
- **`check` auto-recording when the manifest is missing** — the same failure mode in different clothes.
