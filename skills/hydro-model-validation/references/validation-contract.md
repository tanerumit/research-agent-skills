# Validation Contract

## Required Metadata

Identify before interpreting model output:

- Observed and simulated variables, units, and time step.
- Gauge/station IDs and spatial locations.
- Calibration, validation, historical, and scenario periods.
- Missing-data handling and temporal aggregation.
- Metrics used and whether higher or lower is better.
- Thresholds or vulnerability definitions.
- Baseline against which scenarios are compared.

## Wflow Pattern

Wflow writes per-gauge discharge to `output.csv`, with one column per station ID declared in the TOML. Station-ID alignment between observations and `output.csv` columns is the first concrete check; misalignment can produce plausible-looking metrics for the wrong gauges.

For stress-test interpretation, name whether the baseline is observed flow or an unperturbed simulation such as `cst_0`.

## Metric Guidance

| Metric | Use | Caveat |
|---|---|---|
| Bias / percent bias | Water balance error | Hides timing errors |
| NSE | Hydrograph fit | Overweights high flows |
| log-NSE / KGE on log-flows | Low-flow fit | Required for drought-relevant work |
| KGE | Correlation, bias, variability | Inspect components |
| RMSE / MAE | Absolute error | Scale-dependent |
| Flow duration curve | Distributional behavior | Loses timing |
| Seasonal climatology | Monthly/seasonal patterns | Hides event errors |
| Threshold exceedance | Vulnerability analysis | Sensitive to threshold choice |
