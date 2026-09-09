# Indicator catalog

Load when defining or computing a named streamflow-regime indicator. The catalog
is organized on the natural-flow-regime **five facets** and grouped into four
decision-keyed families. Every indicator maps to one facet (occasionally two);
a defensible set spans all five.

## The five facets

The organizing vocabulary is the natural flow regime: ecological integrity
depends on the whole pattern of flow variation, not a single minimum flow, and
that pattern decomposes into five facets that were coined to make flow
*alteration* analysable ([@poff-1997](bibliography.md#^poff-1997)).

- **Magnitude** — amount of water passing a point per unit time (absolute or normalised).
- **Frequency** — how often a flow above/below a given magnitude recurs (inverse to magnitude).
- **Duration** — length of time associated with a defined flow condition.
- **Timing** — predictability/seasonal regularity of flows of a given magnitude.
- **Rate of change** ("flashiness") — how quickly flow moves between magnitudes.

A review of 171 indices maps every one onto these five facets, subdividing
magnitude, frequency and duration into low/average/high bands for nine
sub-components in total ([@olden-2003](bibliography.md#^olden-2003)).

## Family 1 — Regime-alteration and environmental-flow indicators

Question: *how has the whole regime departed from a natural baseline?*

- **Indicators of Hydrologic Alteration (IHA)** — 32 parameters across the five
  facet groups (monthly magnitudes; magnitude and duration of annual extremes;
  timing of annual extremes; frequency and duration of high/low pulses; rate and
  frequency of flow changes), each computed per water-year from daily data.
  Alteration is assessed by comparing inter-annual central tendency and
  dispersion between user-defined pre- and post-impact periods, yielding 64
  alteration indicators; mean and coefficient of variation are the recommended
  summaries where the distribution supports them ([@richter-1996](bibliography.md#^richter-1996)).
- **Ecodeficit / ecosurplus** — dimensionless FDC-based alteration metrics: the
  area between the unregulated and regulated median annual FDCs where regulation
  respectively reduces or augments flow, normalised by the unregulated-curve
  area, computable annually or seasonally ([@gao-2009](bibliography.md#^gao-2009)).
- **ERFA (Ecological Risk due to Flow Alteration)** — screening-level
  classification built on the RVA/IHA concept: count how many indicators depart
  beyond defined significance thresholds between a baseline and a scenario
  period, then map the count to a traffic-light risk class. The canonical form
  uses ten Monthly Flow Regime Indicators — five high-flow and five low-flow,
  capturing magnitude/frequency as the median and IQR of per-year variables and
  timing as the modal month of extremes — with risk classes No/Low/Medium/High
  at 0 / 1 / 2–3 / 4–5 significantly changed indicators
  ([@laize-2014](bibliography.md#^laize-2014); [@thompson-2014](bibliography.md#^thompson-2014));
  a documented R implementation exists
  ([@laize-thompson-2019](bibliography.md#^laize-thompson-2019)). Extended
  variants apply the same count-based classification to fuller IHA-style sets
  from daily data (e.g., 35 metrics × median/IQR = 70 indicators grouped into
  high-flow, monthly, low-flow, rate-of-change, and intermittency groups);
  the class-count thresholds of such variants are implementation-specific and
  must be cited to the implementation, not to the canonical papers.

Environmental-flow practice sits one level up (defining the regime a river
needs). Method reviews classify e-flow approaches into look-up tables, desktop
(hydrological-index) analysis, functional analysis, and hydraulic-habitat
modelling, with no method universally best; hydrological indicators are the raw
material of the *desktop* class ([@acreman-2004](bibliography.md#^acreman-2004)).
Caution: hydrological indices alone assume the pre-disturbance regime is the
ecological optimum — a boundary this skill respects by stopping at alteration
statistics ([@acreman-2004](bibliography.md#^acreman-2004)).

## Family 2 — Low-flow and drought indicators

Question: *how reliable is the dry tail?* Controls are geology, soils and
catchment form, since flow is sustained by slow storages ([@smakhtin-2001](bibliography.md#^smakhtin-2001)).

- **7Q10** — 7-day annual-minimum flow with a 10-year return period; the dominant
  US regulatory design statistic, prized for simplicity but criticised as
  ecologically arbitrary.
- **Q90 / Q95** — low-flow FDC percentiles (flow equalled or exceeded 90–95% of
  the time); the international standard, more transferable than 7Q10.
- **Baseflow index (BFI)** — ratio of baseflow to total flow; indexes groundwater
  contribution and low-flow sustainability.
- **Recession constant** — rate of baseflow decay.

Estimated at-site by low-flow frequency analysis (fitting GEV/lognormal/EV1 to
N-day minima) or regionalised by regression on catchment attributes. No single
low-flow index is treated as sufficient ([@smakhtin-2001](bibliography.md#^smakhtin-2001)).

## Family 3 — High-flow and flood-frequency indicators

Question: *what is the magnitude–return-period relationship for peaks?*

- **Annual-maximum (AM) series** — one peak per year.
- **Peaks-over-threshold (POT) series** — all independent peaks above a threshold.

A single-gauge Alpine comparison found POT more statistically efficient than AM
(more information per record) once the mean exceedance rate exceeds ~1.65/year,
at the cost of subjective threshold selection and peak-independence criteria;
it also reported L-moments outperforming conventional moments and maximum
likelihood, with log-Pearson-III and GEV best for AM — read as a well-argued
case study, not a settled ranking ([@bezak-2014](bibliography.md#^bezak-2014)).
High-flow indicators feed magnitude, frequency and duration (flood magnitude,
recurrence, high-pulse duration) and the upper FDC tail ([@vogel-1995](bibliography.md#^vogel-1995)).

## Family 4 — Whole-regime summaries: FDCs and signatures

Question: *what does the whole regime look like, compactly?*

- **Flow-duration curve (FDC)** — the complement of the CDF of streamflow
  (discharge vs. exceedance probability); the most compact whole-regime summary,
  spanning magnitude and frequency. Classic weakness: period-of-record
  dependence, especially in the low tail ([@vogel-1994](bibliography.md#^vogel-1994); [@vogel-1995](bibliography.md#^vogel-1995)).
- **Median annual FDC** — treats each year's FDC as one observation so a
  *distribution* of annual FDCs supports confidence/recurrence intervals in a
  nonparametric framework; the recommended stable summary of a typical year ([@vogel-1994](bibliography.md#^vogel-1994)).
- **Richards–Baker flashiness index** — sum of absolute day-to-day flow changes
  divided by total discharge; a rate-of-change metric with low inter-annual
  variability, computable trend-only from a single period ([@baker-2004](bibliography.md#^baker-2004)).
- **Seasonal signatures** — amplitude ratio and phase shift of the annual Fourier
  mode capture how a catchment translates seasonal forcing into streamflow
  seasonality, interpretable via linear-reservoir theory; restricted to
  energy-limited humid catchments ([@gnann-2020](bibliography.md#^gnann-2020)).

FDCs underpin a broad application set — hydropower, wasteload allocation,
instream-flow assessment, sedimentation, water allocation, and baseline-vs-
scenario climate-impact contrasts ([@vogel-1995](bibliography.md#^vogel-1995)).
Using a signature to judge a rainfall–runoff model's adequacy is a
model-validation concern, not this layer ([@gnann-2020](bibliography.md#^gnann-2020)).
