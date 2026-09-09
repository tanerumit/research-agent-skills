# R Tooling and Bibliography

## R packages

- `forecast` — Hyndman's package; ARIMA, ETS, automatic model selection, accuracy metrics.
- `fable` / `tsibble` / `feasts` — modern tidyverse-aligned successor.
- `KFAS`, `dlm`, `bsts` — state-space models.
- `WaveletComp`, `biwavelet` — wavelets.
- `arfima`, `fracdiff` — long-memory / fractional differencing.
- `extRemes`, `ismev` — extreme value analysis.
- `changepoint` — exact multiple change points in mean/variance (AMOC, BinSeg, SegNeigh, PELT).
- `bcp` — Bayesian product-partition change-point (posterior probability of change per position).
- `strucchange` — CUSUM/MOSUM fluctuation tests and Bai–Perron structural-break estimation.
- `ecp` — nonparametric multiple change-point analysis for univariate/multivariate data (energy statistic).
- `trend` — Pettitt change-point test plus Mann–Kendall trend variants.

## Bibliography

- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* (3rd ed., free online).
- Box, Jenkins, Reinsel, Ljung, *Time Series Analysis: Forecasting and Control*.
- Chatfield & Xing, *The Analysis of Time Series: An Introduction with R*.
- Salas et al. for hydrological time-series specifics.

### Change-point / regime-shift detection

Method-origin and R-package references (full APA with `sources/methods/` paths in the `## References` section of `SKILL.md`).

- Pettitt (1979), *Applied Statistics* — nonparametric single change-point test.
- Page (1954), *Biometrika* — CUSUM continuous-inspection scheme.
- Barry & Hartigan (1993), *JASA* — Bayesian product-partition change point.
- Bai & Perron (1998, *Econometrica*; 2003, *J. Applied Econometrics*) — multiple structural breaks.
- Killick, Fearnhead & Eckley (2012), *JASA* — PELT exact-and-linear changepoint search.
- James & Matteson (2015), *J. Stat. Softw.* — `ecp` nonparametric multivariate change points.
- Ryberg, Hodgkins & Dudley (2020), *J. Hydrology* — method comparison on US peak-streamflow records.
- Killick & Eckley (2014, `changepoint`); Erdman & Emerson (2007, `bcp`); Zeileis et al. (2002, `strucchange`); Pohlert (2023, `trend`) — R-package documentation.
