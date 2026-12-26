# Selection guide

Load when choosing or reviewing a parsimonious indicator subset. The central problem is choosing a small set that covers the facets the decision needs without unnecessary redundancy. A narrow or prescribed question may need only a few indicators.

## Why redundancy dominates

IHA parameters are strongly intercorrelated (mean monthly flows and monthly-flow variability move together). A review of 171 indices over 420 continental-US gauges found only two to four significant principal-component axes were needed, explaining 75.7% of variance across all streams and 90.5–97.2% within individual stream types ([@olden-2003](bibliography.md#^olden-2003); [@gao-2009](bibliography.md#^gao-2009)). Most of the information in the full pool lives in a handful of orthogonal dimensions, so a large unfiltered set adds cost without independent signal.

## The two-filter selection recipe

Use this recipe when selecting from a large candidate pool with enough data for statistical redundancy analysis. A small, justified or prescribed set needs no PCA; explain its decision relevance and retain the commissioned scope. Where the recipe applies, statistical parsimony is the first filter and domain judgement is the second — no universal best set exists ([@olden-2003](bibliography.md#^olden-2003)).

**Filter 1 — statistical redundancy (PCA):**

1. Compute the candidate indices from daily flow and run PCA on their **correlation** matrix (so all indices weight equally; result is scale-independent).
2. Retain significant axes by the **broken-stick rule**.
3. Within each of the nine flow sub-components (the five facets, with magnitude/frequency/duration split low/average/high), take the index with the highest absolute loading on each significant PC axis. This yields two to four near-independent indices per facet that collectively span the regime.
4. Stratify by hydroclimatic **stream type** where transferability matters — the dominant indices differ by regime (groundwater-dominated vs. snowmelt vs. intermittent).

**Filter 2 — ecological / decision judgement:**

Retain indices the ordination would drop but the decision needs. Timing indices explain little statistical variance yet are ecologically essential (spawning cues, riparian recruitment) and must survive ([@olden-2003](bibliography.md#^olden-2003)). Selection is thus two filters: statistics remove redundancy, domain knowledge guards relevance.

## Applying PCA to IHA alone

The same logic narrowed to the 32 IHA statistics reproduces the pattern — four to eight PCs capture most variance, and small representative subsets (a spring-month flow, a 30-day minimum, a date-of-maximum, a rise rate) fall out. One study argued these compact IHA subsets are still out-represented by the FDC-based ecodeficit/ecosurplus metrics for overall alteration (three eco-flow statistics tracked the full 32-parameter ensemble with adjusted R² > 0.8); present this as a strong single-study claim, not consensus ([@gao-2009](bibliography.md#^gao-2009)).

## Decision-context → facet map

A starting map from decision context to dominant facets and typical indicators. It is a synthesis aid, not a prescription; use the filters above only where applicable.

| Decision context | Dominant facets | Representative indicators | Anchors |
|---|---|---|---|
| Regime-alteration screening (dam, diversion) | all five, baseline-relative | IHA 32-parameter → 64 alteration indicators; ecodeficit/ecosurplus | [@richter-1996](bibliography.md#^richter-1996); [@gao-2009](bibliography.md#^gao-2009) |
| Drought / low-flow reliability | magnitude (low), duration, frequency | 7Q10, Q90/Q95, BFI, recession constant | [@smakhtin-2001](bibliography.md#^smakhtin-2001) |
| Flood risk | magnitude (high), frequency, duration | AM or POT flood quantiles; high-pulse statistics | [@bezak-2014](bibliography.md#^bezak-2014) |
| Whole-regime comparison (baseline vs. scenario) | magnitude, frequency | median annual FDC; FDC-percentile shifts; FDC slope | [@vogel-1994](bibliography.md#^vogel-1994); [@vogel-1995](bibliography.md#^vogel-1995) |
| Rate-of-change / land-use trend | rate of change | Richards–Baker flashiness index; reversal counts | [@baker-2004](bibliography.md#^baker-2004) |
| Seasonality / catchment classification | timing | half-flow date; amplitude ratio and phase shift (humid catchments) | [@gnann-2020](bibliography.md#^gnann-2020) |
