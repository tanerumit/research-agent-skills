# Weather Generator Contract

## Trace Before Editing

- Historical input weather and observation period.
- Weather generator config file.
- Realization count and stress-test combinations.
- Seed or reproducibility mechanism.
- Naming convention for realizations and perturbed scenarios.
- Generated file format, variables, units, and time axis.
- Downstream consumer rule or script.

## Repo Patterns

- `generate_weather.R` produces stochastic realizations from historical weather.
- `impose_climate_change.R` applies per-stress-test temperature and precipitation deltas.
- Stress-test count is `ST_NUM = (temp.step_num + 1) * (precip.step_num + 1)`.
- `cst_0` is the unperturbed baseline realization.
- `run_historical` controls whether `cst_0` is routed through Wflow runs.

## Common Failure Modes

| Symptom | Likely cause |
|---|---|
| Wrong number of outputs | `ST_NUM` formula or `RLZ_NUM * ST_NUM` expansion mismatch |
| R script argument error | Snakefile `shell:` order and `commandArgs` positions drifted |
| Downstream missing input | Generated filename pattern differs from expected Snakemake input |
| Implausible weather | Unit mismatch, seed reuse, perturbation sign, or calendar mismatch |
| Wflow forcing failure | NetCDF variable names, time axis, or missing values |
