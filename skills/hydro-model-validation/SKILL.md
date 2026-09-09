---
name: hydro-model-validation
description: >
  Use when validating, reviewing, or interpreting hydrological model
  outputs. Trigger when discharge series, gauge alignment, output.csv,
  hydrographs, FDCs, signatures, NSE/KGE/log-NSE/bias, thresholds,
  seasonality, or stress-test plausibility appear. Invoke before
  decision-support conclusions.
theme: modeling
version: v0.2.1
---

# Hydrologic Model Validation

## Scope

Validation guidance for hydrological model outputs and performance evidence: gauge alignment, time alignment, units, metrics, diagnostic plots, baseline choice, stress-test plausibility, and decision-support interpretation.

## Non-Goals

- Use `wflow` for configuring, debugging, or running the Wflow model engine.
- Use `abcd-model` for configuring, calibrating, or running an ABCD lumped-conceptual monthly water-balance run.
- Use `climate-projections` for projection statistics and climate change factors.
- Use `weathergenr` for stochastic weather realizations or perturbations.
- Use `data-visualization` for general figure design, and `python-plotting` or `ggplot2` for the plotting code, once validation diagnostics are chosen.
- Treat the role/skill boundary as delivery versus rules: model-validation roles own the assessment deliverable; this skill supplies hydrological validation checks.

Guidance for checking hydrological model outputs and performance. Use with `time-series`, `python-geospatial`, `python-plotting`, and the engine-side skills (`wflow`, `abcd-model`) for model-specific path conventions.

## When To Use

- Comparing simulated and observed discharge.
- Reviewing performance plots or metrics.
- Checking station/gauge alignment and output locations.
- Validating hydrographs, flow duration curves, seasonal climatologies, signatures, threshold metrics.
- Interpreting whether stress-test outputs are plausible enough for decision support.

## Skip When

- Configuring or debugging the Wflow run itself -> use `wflow`.
- Configuring or calibrating an ABCD lumped-conceptual run -> use `abcd-model`.
- Computing change factors or projection statistics -> use `climate-projections`.
- Generating realizations or perturbations -> use `weathergenr`.

## First Moves

1. Confirm the gauge/station mapping between observations and `output.csv` columns *before* trusting any metric.
2. Align time axes explicitly (do not rely on row order); document time-zone, calendar, and aggregation choices.
3. Define the **baseline** for stress-test comparison — observed flows vs unperturbed simulation? This choice is not neutral.

## Repo Pattern

Wflow writes per-gauge discharge to `output.csv`, with one column per station ID declared in the TOML. Station-ID alignment between observations and `output.csv` columns is the first concrete check; misalignment produces metrics that look reasonable but compare the wrong gauges.

In this stress-test repo, the baseline for scenario comparison is typically the unperturbed simulation (`cst_0`), not observed flows. Don't substitute one for the other when interpreting vulnerability.

## Validation Contract

Identify:

- Observed and simulated variables, units, time step.
- Gauge/station IDs and spatial locations.
- Calibration, validation, historical, scenario periods.
- Missing data handling and temporal aggregation.
- Metrics used and direction (higher vs lower is better).
- Thresholds or vulnerability definitions.
- Baseline against which scenarios are compared.

## Rules

- Verify gauge identity and location before interpreting metrics.
- Align observed and simulated time axes explicitly.
- Check units before computing metrics (volume vs rate is the common trap).
- Separate calibration fit, validation performance, and scenario response.
- Report missing-data treatment and excluded periods.
- Use multiple diagnostics: hydrograph, bias, variability, FDC, seasonality, extremes.
- A single scalar score is insufficient evidence for hydrological validity.
- Check stress-test response *direction* for physical plausibility before presenting vulnerability conclusions.

## Metric Guidance

| Metric | Use | Caveat |
|---|---|---|
| Bias / percent bias | Water balance error | Hides timing errors |
| NSE | Hydrograph fit | Overweights high flows |
| log-NSE / KGE on log-flows | Low-flow fit | Common oversight; required for drought-relevant work |
| KGE | Correlation, bias, variability | Inspect components, not just the score |
| RMSE / MAE | Absolute error | Scale-dependent |
| Flow duration curve | Distributional behavior | Loses timing |
| Seasonal climatology | Monthly/seasonal patterns | Hides event errors |
| Threshold exceedance | Vulnerability analysis | Sensitive to threshold choice |

## Verification

- Station IDs and coordinates match between observations and outputs.
- Time zones, calendars, and aggregation periods are aligned.
- Units documented on every plotted/tabulated value.
- Metrics computed on the same valid time window.
- Plots show enough context to inspect timing, seasonality, extremes.
- Scenario comparisons use a consistent, named baseline.
- Report skipped station, time, unit, metric, baseline, or plausibility checks and residual risk.

## Output

- State the observed/simulated variables, gauge mapping, period, metrics, baseline, diagnostics, and validation verdict.
- Separate calibration fit, validation performance, and scenario response evidence.
- Hand off model-engine execution issues to `wflow` and climate forcing/change-factor questions to `climate-projections`.

## References

- `references/validation-contract.md` — required validation metadata, repo pattern, metric guidance, and common checks.
