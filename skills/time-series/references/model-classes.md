# Model classes

Load when fitting or comparing a model family: variants, fitting procedure, and R tools for each. Pick the family by the structure observed in the preliminaries, not by familiarity.

## ARIMA family

- **AR(p)** — current value depends on its own recent past.
- **MA(q)** — current value depends on recent shocks.
- **ARMA(p,q)** — combination, stationary case.
- **ARIMA(p,d,q)** — non-stationary, differenced `d` times to achieve stationarity.
- **SARIMA(p,d,q)(P,D,Q)ₛ** — adds seasonal AR/MA terms at lag `s`.
- **ARIMAX** — exogenous regressors added.

Use Box-Jenkins methodology: identify (ACF / PACF), estimate (`stats::arima` or `forecast::Arima`), diagnose (residual ACF, Ljung-Box, normal Q-Q), forecast.

## State-space / structural

- **Unobserved components models** — local level, local trend, seasonal, cycle, regression. Captures structural change explicitly.
- **Kalman filter / smoother** — handles missing data, measurement error, time-varying parameters.
- **Tools:** `KFAS`, `dlm`, `bsts` (Bayesian).

Use to expose latent structure (trend uncertainty, time-varying coefficient) or when data has irregular gaps.

## Spectral

- **Periodogram** for frequency content. Smooth (Daniell or Bartlett) before inspection.
- **Cross-spectrum / coherence** for two-series relationships.
- **Wavelets** when frequency content varies in time (climate teleconnection bands waxing and waning).
- **Tools:** `stats::spec.pgram`, `WaveletComp`, `biwavelet`.

## Long-memory / fractional

For series with slowly-decaying ACF (Hurst > 0.5 — common in streamflow, climate indices):

- **ARFIMA(p,d,q)** with fractional `d` ∈ (0, 0.5).
- **Hurst exponent** estimation (R/S, DFA).
- **Tools:** `arfima`, `fracdiff`.

## Machine learning models

LSTM, transformers, foundation models (TimesFM, etc.) — appropriate with many series and a pattern that is hard to specify. For forecasting, benchmark against persistence/seasonal naïve and a simple ARIMA/SARIMA under the same horizon and available information; investigate failure to beat them.
