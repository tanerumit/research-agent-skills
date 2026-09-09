---
name: weathergenr
description: >
  Use when integrating, running, debugging, or reviewing the weathergenr R
  weather generator. Trigger when Rscript calls, stochastic realizations,
  stress-test perturbations, RLZ_NUM/ST_NUM, cst_0, generate_weather.R,
  impose_climate_change.R, or Wflow handoffs appear. Invoke before full
  ensemble runs.
theme: modeling
version: v0.1.0
---

# Weathergenr

## Scope

Workflow guidance for the R `weathergenr` weather generator in climate stress-test pipelines: Rscript argument contracts, realization and stress-test expansion, `cst_0` baseline handling, generated weather files, perturbation scripts, and Snakemake handoffs to Wflow forcing.

## Non-Goals

- Use `snakemake` for Snakefile expansion logic when no R/weathergenr behavior is involved.
- Use `wflow` for validating Wflow forcing input format and model-engine behavior.
- Use `climate-projections` for computing CMIP/ISIMIP climate change factors.
- Treat the role/skill boundary as delivery versus rules: project roles own stress-test design; this skill supplies weathergenr-specific checks.

Guidance for the R `weathergenr` weather generator inside reproducible climate stress-test workflows. Use with `r-discipline`, `time-series`, and `snakemake`.

## When To Use

- Editing R scripts that call or wrap `weathergenr` (`generate_weather.R`, `impose_climate_change.R`).
- Changing positional `Rscript --vanilla` arguments invoked from a Snakefile.
- Generating stochastic weather realizations for stress tests.
- Applying temperature or precipitation perturbations to generated weather.
- Debugging missing realization files, wrong stress-test IDs, or downstream forcing mismatches.

## Skip When

- Working on stress-test combinatorial expansion in Snakefiles only (no R code) → use `snakemake`.
- Validating Wflow forcing input format -> use `wflow`.
- Computing change factors from CMIP/ISIMIP -> use `climate-projections`.

## First Moves

1. Diff the Snakefile `shell:` argument order against the R script's `commandArgs(trailingOnly=TRUE)` parsing — drift here is the most common bug.
2. Confirm `RLZ_NUM` and the per-realization × per-stress-test expansion match expected output count.
3. Run a small fixture (1–2 realizations, 1 stress-test combo) before launching full ensembles.

## Repo Patterns

- `generate_weather.R` produces stochastic realizations from historical weather; `impose_climate_change.R` applies per-stress-test temperature and precipitation deltas.
- Stress-test count: `ST_NUM = (temp.step_num + 1) * (precip.step_num + 1)`. Off-by-one bugs here are the leading cause of "wrong number of outputs."
- `cst_0` is the unperturbed (baseline) realization. The `run_historical` flag toggles whether `cst_0` is routed through Wflow runs: `ST_START = 0` (run it) vs `ST_START = 1` (skip it).

## Workflow Contract

Before changing code, trace:

- Historical input weather and observation period.
- Weather generator config file.
- Realization count and stress-test combinations.
- Seed or reproducibility mechanism.
- Naming convention for realizations and perturbed scenarios.
- Generated file format, variables, units, time axis.
- Downstream consumer rule or script.

## Rules

- Snakemake argument order and R `commandArgs(trailingOnly = TRUE)` parsing must stay synchronized.
- Make randomness explicit through seeds, realization IDs, or recorded run metadata.
- Preserve realization and stress-test naming conventions expected downstream.
- Precipitation perturbations must produce non-negative outputs unless a documented method allows otherwise.
- Check temperature perturbation unit consistency before applying deltas.
- Validate generated time ranges, calendar regularity, missing values, and variable units before routing to Wflow forcing.
- Keep `cst_0` baseline behavior explicit, especially when `run_historical` is involved.
- Prefer small fixture runs for interface changes before full ensembles.

## Verification

- Expected number of realization files exists.
- Time axis matches the configured simulation period.
- Variables have expected names and units.
- No unintended missing values introduced.
- Realizations differ when they should and reproduce when seeded.
- Perturbed scenarios preserve the expected file naming and indexing scheme.
- Report skipped argument, expansion, seed, perturbation, file-count, or downstream handoff checks and residual risk.

## Output

- State the R scripts, Snakefile argument order, realization count, stress-test count, baseline handling, fixture result, and validation status.
- Separate weathergenr interface bugs from Snakemake-only expansion issues and Wflow forcing validation.
- Hand off Snakefile mechanics to `snakemake` and Wflow input checks to `wflow`.

## References

- `references/weather-generator-contract.md` — workflow contract, repo patterns, validation checks, and common failure modes.

## Common Failure Modes

| Symptom | Most likely cause |
|---|---|
| Wrong number of outputs | `ST_NUM` formula or `RLZ_NUM × ST_NUM` expansion mismatch |
| R script argument error | Snakefile `shell:` order vs `commandArgs` positions drifted |
| Downstream missing input | Generated filename pattern vs Snakemake expected input |
| Implausible weather | Unit mismatch, seed reuse, perturbation sign, calendar mismatch |
| Wflow forcing failure | NetCDF variable names, time axis, or missing values |
