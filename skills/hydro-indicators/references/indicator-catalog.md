# Indicator catalog

Load when defining or computing a named streamflow-regime indicator. The catalog is organized on the natural-flow-regime **five facets** and grouped into four decision-keyed families. Every indicator maps to one facet (occasionally two); a defensible set covers the facets required by the decision, which may be narrower than all five.

## The five facets

The organizing vocabulary is the natural flow regime: ecological integrity depends on the whole pattern of flow variation, not a single minimum flow, and that pattern decomposes into five facets that were coined to make flow *alteration* analysable ([@poff-1997](bibliography.md#^poff-1997)).

- **Magnitude** — amount of water passing a point per unit time (absolute or normalised).
- **Frequency** — how often a flow above/below a given magnitude recurs (inverse to magnitude).
- **Duration** — length of time associated with a defined flow condition.
- **Timing** — predictability/seasonal regularity of flows of a given magnitude.
- **Rate of change** ("flashiness") — how quickly flow moves between magnitudes.

A review of 171 indices maps every one onto these five facets, subdividing magnitude, frequency and duration into low/average/high bands for nine sub-components in total ([@olden-2003](bibliography.md#^olden-2003)).

## Family 1 — Regime-alteration and environmental-flow indicators

Question: *how has the whole regime departed from a natural baseline?*

- **Indicators of Hydrologic Alteration (IHA)** — 32 parameters across the five facet groups (monthly magnitudes; magnitude and duration of annual extremes; timing of annual extremes; frequency and duration of high/low pulses; rate and frequency of flow changes), each computed per water-year from daily data. Alteration is assessed by comparing inter-annual central tendency and dispersion between user-defined pre- and post-impact periods, yielding 64 alteration indicators; mean and coefficient of variation are the recommended summaries where the distribution supports them ([@richter-1996](bibliography.md#^richter-1996)).
- **Ecodeficit / ecosurplus** — dimensionless FDC-based alteration metrics: the area between the unregulated and regulated median annual FDCs where regulation respectively reduces or augments flow, normalised by the unregulated-curve area, computable annually or seasonally ([@gao-2009](bibliography.md#^gao-2009)).
- **ERFA (Ecological Risk due to Flow Alteration)** — screening-level classification built on the RVA/IHA concept: count how many indicators depart beyond defined significance thresholds between a baseline and a scenario period, then map the count to a traffic-light risk class. The canonical form uses ten Monthly Flow Regime Indicators — five high-flow and five low-flow, capturing magnitude/frequency as the median and IQR of per-year variables and timing as the modal month of extremes — with risk classes No/Low/Medium/High at 0 / 1 / 2–3 / 4–5 significantly changed indicators ([@laize-2014](bibliography.md#^laize-2014); [@thompson-2014](bibliography.md#^thompson-2014)); a documented R implementation exists ([@laize-thompson-2019](bibliography.md#^laize-thompson-2019)). Extended variants apply the same count-based classification to fuller IHA-style sets from daily data (e.g., 35 metrics × median/IQR = 70 indicators grouped into high-flow, monthly, low-flow, rate-of-change, and intermittency groups); the class-count thresholds of such variants are implementation-specific and must be cited to the implementation, not to the canonical papers.

Environmental-flow practice sits one level up (defining the regime a river needs). Method reviews classify e-flow approaches into look-up tables, desktop (hydrological-index) analysis, functional analysis, and hydraulic-habitat modelling, with no method universally best; hydrological indicators are the raw material of the *desktop* class ([@acreman-2004](bibliography.md#^acreman-2004)). Caution: hydrological indices alone assume the pre-disturbance regime is the ecological optimum — a boundary this skill respects by stopping at alteration statistics ([@acreman-2004](bibliography.md#^acreman-2004)).

## Family 2 — Low-flow and drought indicators

Question: *how reliable is the dry tail?* Controls are geology, soils and catchment form, since flow is sustained by slow storages ([@smakhtin-2001](bibliography.md#^smakhtin-2001)).

- **7Q10** — 7-day annual-minimum flow with a 10-year return period; the dominant US regulatory design statistic, prized for simplicity but criticised as ecologically arbitrary.
- **Q90 / Q95** — low-flow FDC percentiles (flow equalled or exceeded 90–95% of the time); the international standard, more transferable than 7Q10.
- **Baseflow index (BFI)** — ratio of baseflow to total flow; indexes groundwater contribution and low-flow sustainability.
- **Recession constant** — rate of baseflow decay.

Estimated at-site by low-flow frequency analysis (fitting GEV/lognormal/EV1 to N-day minima) or regionalised by regression on catchment attributes. No single low-flow index is treated as sufficient ([@smakhtin-2001](bibliography.md#^smakhtin-2001)). Before reporting an at-site low-flow return level such as 7Q10, apply [Reporting or withholding a return level](#reporting-or-withholding-a-return-level).

## Family 3 — High-flow and flood-frequency indicators

Question: *what is the magnitude–return-period relationship for peaks?*

- **Annual-maximum (AM) series** — one peak per year.
- **Peaks-over-threshold (POT) series** — all independent peaks above a threshold.

A single-gauge Alpine comparison found POT more statistically efficient than AM (more information per record) once the mean exceedance rate exceeds ~1.65/year, at the cost of subjective threshold selection and peak-independence criteria; it also reported L-moments outperforming conventional moments and maximum likelihood, with log-Pearson-III and GEV best for AM — read as a well-argued case study, not a settled ranking ([@bezak-2014](bibliography.md#^bezak-2014)). High-flow indicators feed magnitude, frequency and duration (flood magnitude, recurrence, high-pulse duration) and the upper FDC tail ([@vogel-1995](bibliography.md#^vogel-1995)).

## Reporting or withholding a return level

Load this section before publishing any at-site T-year level from Family 2 or Family 3. A fitted distribution always returns a number; the decision is whether the record supports it. Observed records are normally too short to quantify extreme low flows directly, so a fitted distribution extrapolates beyond the observed probabilities, and no distribution is known to be correct ([@smakhtin-2001](bibliography.md#^smakhtin-2001)). In a single-gauge flood study, the estimated quantiles depended mostly on the distribution selected, especially at high return periods, and the AM-versus-POT difference was small by comparison ([@bezak-2014](bibliography.md#^bezak-2014)).

Probability convention: a flood T-year level is the (1 − 1/T) non-exceedance quantile of annual maxima; a low-flow T-year level such as 7Q10 is the 1/T non-exceedance quantile of annual N-day minima.

Decide in this order:

1. **Count support.** Use *n*, the number of usable annual blocks (years with a complete or completeness-qualified extreme), not the calendar span. State the completeness rule. When several ensemble members or runs are pooled into one sample, report the member count as well as the pooled *n*: pooled blocks add support only to the extent that members are independent realisations of the same climate, so pooled *n* overstates support for members that share forcing or initial state.
2. **Compare T with n.** Report the ratio *T*/*n*. At *T*/*n* ≤ 1, the level lies within the range of probabilities the record samples. Above 1, it rests on the distribution's tail shape, and the sampling uncertainty widens with *T*/*n*. Where to withhold is a project or guideline choice; state the rule used and do not present it as a statistical constant.
3. **Check the fit is admissible.** Withhold when the estimator cannot produce a valid fit: a constant or near-constant sample, impossible sample moments or parameters, or a non-finite quantile. Annual minima containing zero flows need explicit treatment: a continuous distribution fitted through the zeros assigns probability to negative flow unless bounded at zero. Use a conditional (mixed) model with a separate zero-flow probability, or withhold. Treat zeros as censored when it is unclear whether they are real or below the gauge's measuring limit ([@smakhtin-2001](bibliography.md#^smakhtin-2001)). When the estimated zero-flow probability is at least 1/T, report the T-year low flow as zero, with that probability and *n*. This zero is an estimate, not a zero-filled gap.
4. **Attach uncertainty or say it is absent.** Report a confidence interval for the level, with its method. If the implementation produces no interval, say so beside the value rather than letting a point estimate read as exact.
5. **Publish the outcome.** Report the value with its record, or withhold it with its reason. A withheld level is an explicit gap with a reason. Do not replace it with zero, a value from another estimator, or a silently dropped row. A request outside the implementation's validated domain, such as an untested probability, is a configuration error to fix, not a data-driven withholding.

Worked decisions (illustrative records, not thresholds):

- **Report.** A gauge has 60 usable annual maxima from one observed record, and the question asks for the 20-year flood (*T*/*n* = 0.33). An L-moment GEV fit is admissible. Report: the value; *n* = 60 annual blocks with the completeness rule; *T* = 20 and *T*/*n* = 0.33; the estimator and distribution (L-moment GEV, annual maxima); and the confidence interval with its method, or the statement that none was computed.
- **Withhold.** A gauge has 15 usable annual 7-day minima, and the question asks for the 100-year low flow (*T*/*n* ≈ 6.7). The level would rest almost entirely on the assumed tail, and so on distribution choice. Withhold the level: record it as a gap with the reason (15 usable annual minima cannot support a 100-year level), and keep the block count and attempted estimator in the evidence. The same output applies at adequate *n* when the fit is inadmissible, for example when the sample L-moments fall outside the distribution's admissible range, or when the minima are near-constant because they sit at the gauge's lowest measurable flow. Offer a lower *T*, a regional estimate, or a longer record as the next step rather than the withheld number.

## Family 4 — Whole-regime summaries: FDCs and signatures

Question: *what does the whole regime look like, compactly?*

- **Flow-duration curve (FDC)** — the complement of the CDF of streamflow (discharge vs. exceedance probability); the most compact whole-regime summary, spanning magnitude and frequency. Classic weakness: period-of-record dependence, especially in the low tail ([@vogel-1994](bibliography.md#^vogel-1994); [@vogel-1995](bibliography.md#^vogel-1995)).
- **Median annual FDC** — treats each year's FDC as one observation so a *distribution* of annual FDCs supports confidence/recurrence intervals in a nonparametric framework; the recommended stable summary of a typical year ([@vogel-1994](bibliography.md#^vogel-1994)).
- **Richards–Baker flashiness index** — sum of absolute day-to-day flow changes divided by total discharge; a rate-of-change metric with low inter-annual variability, computable trend-only from a single period ([@baker-2004](bibliography.md#^baker-2004)).
- **Seasonal signatures** — amplitude ratio and phase shift of the annual Fourier mode capture how a catchment translates seasonal forcing into streamflow seasonality, interpretable via linear-reservoir theory; restricted to energy-limited humid catchments ([@gnann-2020](bibliography.md#^gnann-2020)).

FDCs underpin a broad application set — hydropower, wasteload allocation, instream-flow assessment, sedimentation, water allocation, and baseline-vs-scenario climate-impact contrasts ([@vogel-1995](bibliography.md#^vogel-1995)). Using a signature to judge a rainfall–runoff model's adequacy is a model-validation concern, not this layer ([@gnann-2020](bibliography.md#^gnann-2020)).
