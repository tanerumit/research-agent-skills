# Change-point and regime-shift detection

Load before choosing a change-point method, setting a penalty, or reporting a break. Citation keys resolve in `tooling-and-bibliography.md`.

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
