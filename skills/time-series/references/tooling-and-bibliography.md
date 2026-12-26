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

### Works cited

Full entries for the `[@key]` cites in `SKILL.md`: change-point / regime-shift methods and serial-dependence trend corrections. Established heuristics elsewhere rest on the textbooks above and stay uncited.

- Bai, J., & Perron, P. (1998). Estimating and testing linear models with multiple structural changes. *Econometrica*, 66(1), 47–78.
- Bai, J., & Perron, P. (2003). Computation and analysis of multiple structural change models. *Journal of Applied Econometrics*, 18(1), 1–22.
- Barry, D., & Hartigan, J. A. (1993). A Bayesian analysis for change point problems. *Journal of the American Statistical Association*, 88(421), 309–319.
- Hamed, K. H., & Rao, A. R. (1998). A modified Mann-Kendall trend test for autocorrelated data. *Journal of Hydrology*, 204(1–4), 182–196. https://doi.org/10.1016/S0022-1694(97)00125-X
- Erdman, C., & Emerson, J. W. (2007). bcp: An R package for performing a Bayesian analysis of change point problems. *Journal of Statistical Software*, 23(3), 1–13.
- James, N. A., & Matteson, D. S. (2015). ecp: An R package for nonparametric multiple change point analysis of multivariate data. *Journal of Statistical Software*, 62(7), 1–25.
- Kiem, A. S., & Verdon-Kidd, D. C. (2010). Towards understanding hydroclimatic change in Victoria, Australia – preliminary insights into the "Big Dry". *Hydrology and Earth System Sciences*, 14(3), 433–445.
- Killick, R., & Eckley, I. A. (2014). changepoint: An R package for changepoint analysis. *Journal of Statistical Software*, 58(3), 1–19.
- Killick, R., Fearnhead, P., & Eckley, I. A. (2012). Optimal detection of changepoints with a linear computational cost. *Journal of the American Statistical Association*, 107(500), 1590–1598.
- Page, E. S. (1954). Continuous inspection schemes. *Biometrika*, 41(1–2), 100–115.
- Pettitt, A. N. (1979). A non-parametric approach to the change-point problem. *Journal of the Royal Statistical Society: Series C (Applied Statistics)*, 28(2), 126–135.
- Pohlert, T. (2023). *trend: Non-parametric trend tests and change-point detection* (R package version 1.1.6) [Computer software]. CRAN.
- Ryberg, K. R., Hodgkins, G. A., & Dudley, R. W. (2020). Change points in annual peak streamflows: Method comparisons and historical change points in the United States. *Journal of Hydrology*, 583, 124307.
- Yue, S., & Wang, C. (2004). The Mann-Kendall test modified by effective sample size to detect trend in serially correlated hydrological series. *Water Resources Management*, 18(3), 201–218. https://doi.org/10.1023/B:WARM.0000043140.61082.60
- Zeileis, A., Leisch, F., Hornik, K., & Kleiber, C. (2002). strucchange: An R package for testing for structural change in linear regression models. *Journal of Statistical Software*, 7(2), 1–38.
