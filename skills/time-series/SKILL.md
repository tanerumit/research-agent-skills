---
name: time-series
description: >
  Use when analyzing, validating, modeling, or forecasting temporal
  sequences. Trigger when time series, forecast, ARIMA, state-space,
  ACF/PACF, stationarity, decomposition, spectral analysis, walk-forward
  validation, persistence, change point, regime shift, Mann-Kendall or Sen
  trend tests, streamflow, precipitation, or climate-index series appear.
  Invoke when temporal dependence matters. Not for choosing or interpreting
  streamflow-regime indicators for a decision (`hydro-indicators`), sim-vs-obs
  model fit (`hydrologic-modeling`), or projection change factors
  (`climate-projections`).
theme: modeling
version: v0.3.1
---

# Time Series

## Scope

Statistical time-series methods for hydrology and climate: temporal structure, stationarity, decomposition, autocorrelation, model family choice, time-aware validation, forecasting metrics, persistence, spells, and temporal uncertainty.

## Non-Goals

- Use `weather-generation` for designing and validating synthetic weather ensembles.
- Use `hydrologic-modeling` for observed-vs-simulated model output assessment.
- Use `hydro-indicators` to select and interpret streamflow-regime indicators (eflows, low flow, drought, flood frequency); this skill supplies the temporal statistics beneath them.
- Use `climate-projections` for projection horizons, scenarios, calendars, and change factors.
- Use language discipline skills for implementation details.

## When to use

- Analyze a temporal sequence (streamflow, precipitation, temperature, climate-index, demand series).
- Validate a model's *temporal* structure beyond pointwise fit (autocorrelation, spectral content, persistence, spell statistics).
- Design calibration / validation splits that respect temporal dependence.
- Propagate uncertainty through a time-resolved model.

## When **not** to use

- Skip for pure cross-sectional / iid data — the methods here assume temporal ordering matters.
- Skip for decision support or scenario analysis where time is incidental rather than structural; `climate-stress-testing` and `robustness-metrics` cover those.

## Preliminaries — always check first

Before fitting any model:

1. **Visualize.** Time plot first. ACF / PACF second. Lag plot if periodicity is suspected. Fit nothing that has not been looked at.
2. **Identify the sampling regularity.** Regular grid? Missing values? Irregular timestamps? Methods assume regularity unless they explicitly handle gaps (state-space, irregular-sample spectra).
3. **Check stationarity.** Augmented Dickey-Fuller (`adf.test`), KPSS (`kpss.test`), or visual inspection of rolling mean / variance. Most parametric methods assume *weak* stationarity — constant mean, constant variance, autocovariance depending only on lag.
4. **Identify the dominant timescales.** Annual cycle? Diurnal? Multi-decadal trend? Decompose before modelling residuals.

## Decomposition

| Component | What it captures | Tools |
|---|---|---|
| Trend | Long-term direction | LOESS smoothing, regression on time, Mann-Kendall test for monotonic trend |
| Seasonal | Periodic structure tied to calendar | STL, classical seasonal decomposition (`stats::decompose`), harmonic regression |
| Cyclical | Non-calendar quasi-periodicity | Spectral analysis, wavelet decomposition |
| Residual | Stochastic remainder | Modelled by ARIMA / state-space / etc. |

Use **STL** (`stats::stl`) by default — it's robust to outliers, allows non-constant seasonality, and exposes the decomposition explicitly. Multiplicative decomposition only when the variance scales with the level.

## Autocorrelation structure

- **ACF** identifies the order of an MA process and the persistence horizon.
- **PACF** identifies the order of an AR process.
- **Significance bands** at ±1.96/√n. Don't over-interpret single-lag spikes within a long ACF.
- **Ljung-Box** for joint independence over multiple lags. Common diagnostic on residuals.

### Trend significance under serial dependence

Mann–Kendall p-values and Sen slope intervals assume independent years; positive persistence inflates false trends and narrows intervals.

- **Correct the variance on the Sen-detrended series**, and use the same corrected variance for the p-value and the Sen rank interval.
- **On short annual records (about 30–50 years), prefer a lag-1 effective-sample-size correction with bias-corrected r₁** [@yue-wang-2004]. The Hamed–Rao correction [@hamed-rao-1998] counts only autocorrelations passing a significance screen, which at these lengths ignores most real dependence and undercorrects.
- **Verify the chosen correction before reporting:** simulate AR(1) series at the record length with φ spanning the observed r₁, then check that the 5 % false-positive rate and 95 % interval coverage land near nominal.

## Change-point / regime-shift detection

A distinct diagnostic from trend: *did the generating process change, and when?* After a shift the record is no longer one homogeneous sample, and design statistics over the full period are biased.

- **Decide abrupt versus gradual first.** A change-point test and a trend test each have poor power against the other: a step detector on a trending series plants a spurious mid-record break, and a trend test on a stepped series reports a misleading trend.
- Before choosing a method, setting a penalty, or reporting a break, load [`references/change-point-detection.md`](references/change-point-detection.md) for the method table, the penalty check, and the evidence on which tests hold up on noisy streamflow.

## Model classes

Pick by the structure observed in the preliminaries, not by familiarity.

| Observed structure | Family |
|---|---|
| Short-memory dependence, with or without seasonality | ARIMA / SARIMA, ARIMAX with regressors |
| Latent trend, time-varying coefficients, gaps, measurement error | State-space / structural (Kalman) |
| Periodicity, or frequency content that varies in time | Spectral, wavelets |
| Slowly decaying ACF (Hurst > 0.5; common in streamflow and climate indices) | ARFIMA, long-memory |
| Many series and a pattern that is hard to specify | Machine learning, benchmarked against naïve and ARIMA |

Load [`references/model-classes.md`](references/model-classes.md) for each family's variants, fitting procedure, and R tools.

## Calibration / validation discipline

- Preserve temporal dependence in evaluation; random-shuffled folds can leak information and overstate skill.
- **Forecasting:** train on the past and test future targets, using holdout or rolling/expanding forecast origins with refitting at each origin; choose splits for the series length and forecast horizon ([Hyndman & Athanasopoulos](https://otexts.com/fpp3/toolbox.html#time-series-cross-validation)).
- Fit imputation, scaling, decomposition, feature selection, and tuning within each training fold. Apply learned transforms to validation data without refitting; full-record smoothing or decomposition can leak future information.
- For forecasts, state origin, horizon, and information available at prediction time, including whether exogenous covariates are known or separately forecast. Use a gap where overlapping target windows or feature construction would leak information across the split; keep the final evaluation window untouched.
- **Block bootstrap** to preserve dependence structure when generating CIs.
- **Forecast comparators:** persistence/seasonal naïve and, where relevant, climatology, computed from training data and evaluated at the same horizon and information set.
- **Simulation or climate transfer:** use purpose-specific independent assessment that respects dependence, such as split samples or contrasting wet/dry or warm/cold periods (differential split-sample tests). Select a comparator suited to the simulation/transfer question; persistence is not a universal floor ([robustness assessment](https://doi.org/10.5194/hess-25-5013-2021)). Keep held-out targets out of calibration, preprocessing, and model selection; document the forcing information legitimately available.

## Forecasting metrics

- **MAE / RMSE** — pointwise error. RMSE penalizes outliers more.
- **MAPE / sMAPE** — percentage error. Avoid when the series is near zero.
- **MASE (mean absolute scaled error)** — divides MAE by the in-sample MAE of seasonal naïve. Scale-free, comparable across series. Default skill metric.
- **CRPS** for probabilistic forecasts.
- **Reliability / sharpness** decomposition for ensemble / probabilistic forecasts.

## Persistence and spell statistics

For climate / hydrology validation, pointwise metrics under-test the model:

- **Persistence** — autocorrelation at relevant lags (lag-1, lag-7 for daily, lag-12 for monthly). Compare model vs. observed.
- **Spells** — runs above/below a threshold (drought spells, wet-day spells). Distribution of spell lengths matters as much as totals.
- **Quantile-quantile match** at the tails — extremes are where models usually fail.
- **Annual / monthly maxima distributions** — GEV fit to model output should match observations.

## Common pitfalls

- **Fitting on log-transformed data and reporting metrics on the back-transform** without a bias correction. The transform is not symmetric.
- **Treating ARIMA residuals as independent without testing.** Run Ljung-Box.
- **Using AIC / BIC across models with different `d`.** Information criteria are only comparable for models on the same data; differencing changes the data.
- **Reporting random-shuffle CV scores without accounting for dependence or leakage.** Use a design matched to forecasting, simulation, or transfer and preserve independent assessment.
- **Calling a model "skilful" without an appropriate comparator.** For forecasts, include persistence or seasonal naïve at the relevant horizon; simulation/transfer needs a purpose-specific comparator.

## Tooling and bibliography

R packages (`forecast`, `fable`/`feasts`, `KFAS`, `WaveletComp`, `extRemes`, etc.) and the textbook bibliography (Hyndman, Box-Jenkins, Chatfield, Salas) are catalogued in [`references/tooling-and-bibliography.md`](references/tooling-and-bibliography.md).

## Verification

- Confirm sampling regularity, missing timestamps, stationarity, dominant timescales, and baseline choice before model interpretation.
- Verify that the independent design matches the purpose: past-to-future origins for forecasts; dependence-aware split samples or climate contrasts for simulation/transfer.
- Check residual autocorrelation; compare forecasts to persistence/seasonal naïve at the same horizon and information set, and simulations/transfers to their named appropriate comparator.
- Report skipped diagnostics, invalid assumptions, untested baselines, and residual risk.

## Output

- State the temporal data, sampling regularity, model family, validation split, baseline, metrics, diagnostics, and remaining risk.

## References

- Choosing a change-point method, setting its penalty, or reporting a break: [`references/change-point-detection.md`](references/change-point-detection.md)
- Fitting or comparing a model family: [`references/model-classes.md`](references/model-classes.md)
- Choosing an R package, finding a textbook, or resolving a `[@key]` to its full APA entry: [`references/tooling-and-bibliography.md`](references/tooling-and-bibliography.md)
