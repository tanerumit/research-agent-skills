# Computation caveats

Load when computing streamflow-regime indicators. These practitioner-level cautions apply across all four families; ignoring them makes values non-comparable or biased.

## Resolution

Daily mean flow is the standard input. Sensitivity degrades for intervals coarser than a day, and detecting rapid hydropower-type fluctuations needs sub-daily (hourly) data that many records lack ([@richter-1996](bibliography.md#^richter-1996)). Treat sub-daily flashiness as out of routine scope unless the data resolution genuinely supports it.

## Water-year and windowing

Per-year statistics — annual minima/maxima over 1-, 3-, 7-, 30-, 90-day windows; Julian date of extremes; pulse counts relative to a threshold — require a consistent water-year definition and threshold convention. Changing either changes the values, so fix both before computing and record them with the results ([@richter-1996](bibliography.md#^richter-1996)).

## Skew and estimators

Daily flow is highly skewed; product-moment statistics (CV, skewness) are biased even in large samples. Prefer L-moment or nonparametric quantile estimators for FDC percentiles and frequency analysis ([@vogel-1994](bibliography.md#^vogel-1994); [@bezak-2014](bibliography.md#^bezak-2014)).

## Record length and period dependence

Traditional period-of-record FDCs and any baseline-relative comparison are sensitive to the specific years used. Mitigate with the annual-based FDC and explicit confidence/recurrence intervals ([@vogel-1994](bibliography.md#^vogel-1994)). Baseline-deviation indicators (IHA) additionally require a defensible pre-impact window ([@richter-1996](bibliography.md#^richter-1996)).

## Baseline-relative vs. trend-only

Not every indicator needs a baseline. The Richards–Baker flashiness index — the ratio of summed absolute day-to-day flow changes to total discharge — has low inter-annual variability and can be computed trend-only from a single regime period, giving it more power to detect land-use change than most IHA rate-of-change statistics ([@baker-2004](bibliography.md#^baker-2004)).

## Implementation

Prefer an open, standardized implementation over bespoke code, because ad-hoc definitions vary between studies and undermine comparability. The **TOSSH** toolbox computes a basic signature set spanning the five facets plus benchmark and process-based sets, with documented default parameters and user overrides, validated against CAMELS US/GB ([@gnann-2021](bibliography.md#^gnann-2021)). Name it as a compute option, not something to wrap, and state its limits: no built-in signature-uncertainty estimates, and reduced reliability in very wet climates and regulated streams where event separation is hard ([@gnann-2021](bibliography.md#^gnann-2021)).
