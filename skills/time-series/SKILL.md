---
name: time-series
description: >
  Use when analyzing, validating, modeling, or forecasting temporal
  sequences. Trigger when time series, forecast, ARIMA, state-space,
  ACF/PACF, stationarity, decomposition, spectral analysis, walk-forward
  validation, persistence, change point, regime shift, streamflow,
  precipitation, or climate-index series appear. Invoke when temporal
  dependence matters.
theme: modeling
version: v0.2.1
---

# Time Series

## Scope

Statistical time-series methods for hydrology and climate: temporal structure, stationarity, decomposition, autocorrelation, model family choice, time-aware validation, forecasting metrics, persistence, spells, and temporal uncertainty.

## Non-Goals

- Use `weathergenr` for the R weather-generator engine that produces stress-test ensembles.
- Use `hydro-model-validation` for observed-vs-simulated model output assessment.
- Use `climate-projections` for projection horizons, scenarios, calendars, and change factors.
- Use language discipline skills for implementation details.
- Treat the role/skill boundary as methods reference versus deliverable ownership.

Methods skill. Reference for the statistical and methodological tools applied to univariate and multivariate temporal data — particularly in hydrological and climate contexts where persistence, seasonality, regime shifts, and ensemble structure dominate.

## When to use

- Analyze a temporal sequence (streamflow, precipitation, temperature, climate-index, demand series).
- Validate a model's *temporal* structure beyond pointwise fit (autocorrelation, spectral content, persistence, spell statistics).
- Design calibration / validation splits that respect temporal dependence.
- Propagate uncertainty through a time-resolved model.

## When **not** to use

- Skip for pure cross-sectional / iid data — the methods here assume temporal ordering matters.
- Skip for decision support / scenario exploration where time is incidental rather than structural — see `what-if-oracle` or `scientific-exploration` instead.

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

## Change-point / regime-shift detection

A distinct diagnostic from trend: *did the generating process change, and when?* Change-point detection (hydrology: **regime shift** / **step change**) marks the onset of non-stationarity — after a shift the record is no longer one homogeneous sample and design statistics over the full period are biased [@killick-2014]. Applications: streamflow regime shifts, climate-index phase/step changes, precipitation baseline departures.

- **Decide abrupt vs. gradual first.** A change-point test models piecewise-constant segments with abrupt jumps; a trend test models smooth monotonic drift. Each has poor power against the other — a step-detector on a trending series plants a spurious break mid-record; a trend test on a stepped series reports a misleading "trend" [@pettitt-1979]. Hydroclimatic steps are often circulation-driven regime switches, not drifts [@kiem-2010].
- **Place the method on three axes:** single vs. multiple changes; what changes (mean / variance / full distribution); offline (retrospective) vs. online (sequential) [@killick-2014].

| When | Family (R package) | Why |
|---|---|---|
| Single step in the mean of a skewed hydrological series, unknown time | **Pettitt** (`trend::pettitt.test`) | Distribution-free rank test, robust to non-normality; one change only, weak against trends / multiple breaks [@pettitt-1979; @pohlert-trend] |
| Real-time monitoring — signal a shift with minimal delay | **CUSUM** (`strucchange` fluctuation tests) | Sequential cumulative-sum design; also used retrospectively on regression residuals [@page-1954; @zeileis-2002] |
| *Whether / where* a change occurred matters more than a point estimate | **Bayesian bcp** (`bcp`) | Posterior probability of change per position; strong on short blocks / outliers, assumes Gaussian [@barry-hartigan-1993; @erdman-2007] |
| Shift in a regression relationship or trend, multiple unknown breaks | **Bai–Perron** (`strucchange::breakpoints`) | Estimates number + dates of coefficient breaks; sequential-supF or BIC selection [@bai-perron-1998; @bai-perron-2003] |
| Many changes in mean / variance of a long univariate record | **PELT** (`changepoint::cpt.*`) | Exact global segmentation at near-linear cost; penalty (SIC/BIC) sets the count [@killick-2012; @killick-2014] |
| Distributional or multivariate change, minimal assumptions | **Energy-statistic ecp** (`ecp::e.divisive`) | Detects any distributional change incl. higher moments / dependence; quadratic, ≤ a few thousand obs [@james-2015] |

- **Check the penalty** — the crux of any multiple-change analysis: too low plants spurious short segments. Verify by plotting the fitted segmentation [@killick-2014].
- **Select on data resembling yours, not on general rules.** On noisy US peak-streamflow records, parametric *and Bayesian* methods underperformed even after log-transform and most nonparametric methods over-detected; the simple Pettitt test was most effective for location shifts, the Mood test for scale [@ryberg-2020]. `bcp` wins on low-noise short-block simulations [@erdman-2007] yet loses to Pettitt on noisy streamflow [@ryberg-2020] — performance is data-dependent, so benchmark against simulated ground truth or records with documented change points [@ryberg-2020].

## Model classes

Pick by the structure observed in step 1, not by familiarity.

### ARIMA family

- **AR(p)** — current value depends on its own recent past.
- **MA(q)** — current value depends on recent shocks.
- **ARMA(p,q)** — combination, stationary case.
- **ARIMA(p,d,q)** — non-stationary, differenced `d` times to achieve stationarity.
- **SARIMA(p,d,q)(P,D,Q)ₛ** — adds seasonal AR/MA terms at lag `s`.
- **ARIMAX** — exogenous regressors added.

Use Box-Jenkins methodology: identify (ACF / PACF), estimate (`stats::arima` or `forecast::Arima`), diagnose (residual ACF, Ljung-Box, normal Q-Q), forecast.

### State-space / structural

- **Unobserved components models** — local level, local trend, seasonal, cycle, regression. Captures structural change explicitly.
- **Kalman filter / smoother** — handles missing data, measurement error, time-varying parameters.
- **Tools:** `KFAS`, `dlm`, `bsts` (Bayesian).

Use to expose latent structure (trend uncertainty, time-varying coefficient) or when data has irregular gaps.

### Spectral

- **Periodogram** for frequency content. Smooth (Daniell or Bartlett) before inspection.
- **Cross-spectrum / coherence** for two-series relationships.
- **Wavelets** when frequency content varies in time (climate teleconnection bands waxing and waning).
- **Tools:** `stats::spec.pgram`, `WaveletComp`, `biwavelet`.

### Long-memory / fractional

For series with slowly-decaying ACF (Hurst > 0.5 — common in streamflow, climate indices):

- **ARFIMA(p,d,q)** with fractional `d` ∈ (0, 0.5).
- **Hurst exponent** estimation (R/S, DFA).
- **Tools:** `arfima`, `fracdiff`.

### Machine learning models

LSTM, transformers, foundation models (TimesFM, etc.) — appropriate with many series and a pattern that is hard to specify. **Always benchmark against** persistence and a simple ARIMA / SARIMA — failing to beat persistence is a red flag, not a methodological inconvenience.

## Calibration / validation discipline

- **Never random-shuffle a time series.** Holdout *in time*: train on the past, validate on the future.
- **Walk-forward / expanding-window cross-validation** for short series. Refit at each step.
- **Block bootstrap** to preserve dependence structure when generating CIs.
- **Persistence baseline** (forecast = last observation, or seasonal naïve) is the floor every model must clear.
- **Climatology baseline** (long-term seasonal average) is the second floor for climate / hydrology series.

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
- **Reporting CV scores from random shuffle.** Information leakage from the future. Always time-aware.
- **Calling a model "skilful" without a baseline.** Skill is *relative*; persistence is the minimum yardstick.

## Tooling and bibliography

R packages (`forecast`, `fable`/`feasts`, `KFAS`, `WaveletComp`, `extRemes`, etc.) and the textbook bibliography (Hyndman, Box-Jenkins, Chatfield, Salas) are catalogued in [`references/tooling-and-bibliography.md`](references/tooling-and-bibliography.md).

## Verification

- Confirm sampling regularity, missing timestamps, stationarity, dominant timescales, and baseline choice before model interpretation.
- Use time-respecting validation such as holdout-in-time or walk-forward validation.
- Check residual autocorrelation and compare forecasts to persistence or seasonal naive baselines.
- Report skipped diagnostics, invalid assumptions, untested baselines, and residual risk.

## Output

- State the temporal data, sampling regularity, model family, validation split, baseline, metrics, diagnostics, and remaining risk.

## References

Works cited by the change-point / regime-shift section. Established heuristics elsewhere in this skill rest on the textbook bibliography in [`references/tooling-and-bibliography.md`](references/tooling-and-bibliography.md) and stay uncited.

- Bai, J., & Perron, P. (1998). Estimating and testing linear models with multiple structural changes. *Econometrica*, 66(1), 47–78.
- Bai, J., & Perron, P. (2003). Computation and analysis of multiple structural change models. *Journal of Applied Econometrics*, 18(1), 1–22.
- Barry, D., & Hartigan, J. A. (1993). A Bayesian analysis for change point problems. *Journal of the American Statistical Association*, 88(421), 309–319.
- Erdman, C., & Emerson, J. W. (2007). bcp: An R package for performing a Bayesian analysis of change point problems. *Journal of Statistical Software*, 23(3), 1–13.
- James, N. A., & Matteson, D. S. (2015). ecp: An R package for nonparametric multiple change point analysis of multivariate data. *Journal of Statistical Software*, 62(7), 1–25.
- Kiem, A. S., & Verdon-Kidd, D. C. (2010). Towards understanding hydroclimatic change in Victoria, Australia – preliminary insights into the "Big Dry". *Hydrology and Earth System Sciences*, 14(3), 433–445.
- Killick, R., & Eckley, I. A. (2014). changepoint: An R package for changepoint analysis. *Journal of Statistical Software*, 58(3), 1–19.
- Killick, R., Fearnhead, P., & Eckley, I. A. (2012). Optimal detection of changepoints with a linear computational cost. *Journal of the American Statistical Association*, 107(500), 1590–1598.
- Page, E. S. (1954). Continuous inspection schemes. *Biometrika*, 41(1–2), 100–115.
- Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. *Journal of the Royal Statistical Society: Series C (Applied Statistics)*, 28(2), 126–135.
- Pohlert, T. (2023). *trend: Non-parametric trend tests and change-point detection* (R package version 1.1.6) [Computer software]. CRAN.
- Ryberg, K. R., Hodgkins, G. A., & Dudley, R. W. (2020). Change points in annual peak streamflows: Method comparisons and historical change points in the United States. *Journal of Hydrology*, 583, 124307.
- Zeileis, A., Leisch, F., Hornik, K., & Kleiber, C. (2002). strucchange: An R package for testing for structural change in linear regression models. *Journal of Statistical Software*, 7(2), 1–38.
