# Validation

Load before computing or interpreting metrics, choosing diagnostics, or writing a validation verdict. Citation keys resolve in `bibliography.md`.

## Required metadata

Identify before interpreting model output:

- Observed and simulated variables, units, and time step.
- Gauge or station IDs and spatial locations.
- Calibration, validation, historical, and scenario periods.
- Missing-data handling and temporal aggregation.
- Metrics used and whether higher or lower is better.
- Thresholds or vulnerability definitions.
- Baseline against which scenarios are compared.

## Rules

- Verify gauge identity and location before interpreting metrics. Engines write one output column per declared station; Wflow, for example, writes per-gauge discharge to `output.csv` with one column per station ID in the TOML. Misaligned IDs give plausible metrics for the wrong gauges.
- Align observed and simulated time axes explicitly, and compute every metric on the same valid time window.
- Check units before computing metrics.
- Separate calibration fit, validation performance, and scenario response.
- Report missing-data treatment and excluded periods.
- Use several diagnostics: hydrograph, bias, variability, flow duration curve, seasonality, extremes. A single scalar score is insufficient evidence of hydrological validity.

## Metric guidance

| Metric | Use | Caveat |
|---|---|---|
| Bias / percent bias | Water balance error | Hides timing errors |
| NSE | Hydrograph fit | Overweights high flows |
| KGE | Correlation, bias, variability | Inspect components, not only the score |
| Low-flow quantiles, deficits, spells | Drought behavior | Match diagnostics to the decision |
| RMSE / MAE | Absolute error | Scale-dependent |
| Flow duration curve | Distributional behavior | Loses timing |
| Seasonal climatology | Monthly or seasonal patterns | Hides event errors |
| Threshold exceedance | Vulnerability analysis | Sensitive to threshold choice |

For drought work, combine low-flow distribution and event diagnostics; no single transformed score is mandatory. When using log-NSE, document units, the transformation, zero and negative-flow handling, any offset, excluded values, and sensitivity to that choice. Retain zero-flow frequency and duration where relevant. Avoid KGE or KGE′ on log flows: unit dependence and numerical instability can distort performance [@santos-2018](bibliography.md#^santos-2018).

## Benchmarks

A score means little without a reference.

- NSE compares the model with the observed mean. In a strongly seasonal regime the mean is a weak reference and a high NSE is easy; compare with the seasonal climatology instead [@schaefli-gupta-2007](bibliography.md#^schaefli-gupta-2007).
- KGE has no such built-in reference. Simulating the observed mean gives KGE ≈ −0.41, so KGE = 0 is not the threshold that NSE = 0 is, and thresholds must not be carried from one score to the other [@knoben-2019](bibliography.md#^knoben-2019).
- State a lower benchmark, such as climatology or a simple uncalibrated model, and where possible an upper benchmark, such as the best fit a flexible model reaches on the same data. The pair shows how much of the achievable skill the model delivers [@seibert-2018](bibliography.md#^seibert-2018).

## Scenario plausibility

- Name whether the baseline is observed flow or an unperturbed simulation, for example the zero-perturbation member of a stress-test design. Do not substitute one for the other when interpreting vulnerability.
- Check the direction of each response against physical expectation before presenting conclusions: less precipitation or more evaporative demand should not raise mean flow without a stated reason.
- Compare response magnitude with an independent estimate where one exists, such as the climate elasticity of streamflow from the observed record.
- Match the strength of a decision claim to the uncertainty explored and to the evidence of transfer (`calibration.md` § Transfer to changed conditions). Qualify or withhold a claim that rests on a single deterministic trajectory.
