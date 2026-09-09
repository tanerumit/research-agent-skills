---
name: hydro-indicators
description: >
  Use when selecting, computing, or interpreting streamflow-regime indicators
  for a decision. Trigger when eflows, regime alteration, low flow, drought,
  flood frequency, or indicator parsimony appear. Invoke when choosing a
  defensible indicator set; hydro-model-validation owns sim-vs-obs fit.
theme: modeling
version: v0.3.0
---

# Hydrological Indicators

## Scope

Method rules for the indicator layer over a streamflow (discharge) time series: given a stated decision, select a defensible set of streamflow-regime indicators, compute them correctly from daily-or-coarser data, and interpret their values and changes (alteration vs. baseline, trends, scenario deltas). The catalog is organized on the natural-flow-regime five-facet spine — magnitude, frequency, duration, timing, rate of change — and four decision-keyed families: regime-alteration/eflows, low-flow/drought, high-flow/flood, and whole-regime summaries. This skill owns only the indicator layer; it does not sequence an assessment, score a model, or aggregate across scenarios.

This skill is reference material consulted by several roles (cst-architect choosing performance metrics, python-engineer/analyst sessions computing indicators, wiki-author synthesis) rather than one owning role; see `role-design` for the role/skill split.

## Non-Goals

- Use `hydro-model-validation` for model-fit metrics (NSE, KGE, log-NSE, bias) that score simulated-vs-observed agreement; where an FDC percentile or signature is used to judge model adequacy it belongs there, and here only when characterizing a regime for a decision.
- Use `climate-stress-testing` for the vulnerability-assessment sequence; it consumes a chosen indicator set as performance metrics and owns everything around the response surface.
- Use `robustness-metrics` for decision-robustness aggregation (regret, satisficing, maximin) across an option×scenario matrix; this skill produces the per-scenario values it aggregates.
- Use `time-series` for generic temporal machinery (stationarity, forecasting, decomposition); this skill supplies the hydrological catalog, not the statistics engine.
- Treat eflows flow–ecology response modelling, sub-daily/hydropeaking indices, and software-package internals as out of scope; eflows stops at alteration statistics, sub-daily is named but thin, and implementations are named as compute options only.

## Operating Rules

- Fix the decision context and its required facet coverage before touching data; the indicator encodes what the decision cares about and cannot be chosen in the abstract ([@poff-1997](references/bibliography.md#^poff-1997); [@olden-2003](references/bibliography.md#^olden-2003)).
- Use the five-facet spine (magnitude, frequency, duration, timing, rate of change) as the coverage checklist; a defensible set spans all five rather than over-sampling the facet that is cheapest to compute ([@poff-1997](references/bibliography.md#^poff-1997); [@olden-2003](references/bibliography.md#^olden-2003)).
- Load `references/indicator-catalog.md` to match an indicator family to the question: regime-alteration/eflows → IHA, ecodeficit/ecosurplus, and ERFA risk screening; low-flow/drought → 7Q10, Q90/Q95, BFI, recession constant; flood → AM or POT flood quantiles; whole-regime → FDC and the median annual FDC.
- Compute regime-alteration indicators baseline-relative — comparing central tendency and dispersion of each parameter between a defensible pre-impact and post-impact window — not in absolute terms ([@richter-1996](references/bibliography.md#^richter-1996)).
- Run the redundancy filter before reporting a subset: PCA on the correlation matrix, retain axes by the broken-stick rule, and take the highest-loading index per facet sub-component; load `references/selection-guide.md` for the recipe and the decision-context map ([@olden-2003](references/bibliography.md#^olden-2003)).
- Never drop ecologically essential timing indices on statistical grounds alone; parsimony is a first filter and domain judgement is the second, because timing carries little variance yet strong ecological meaning ([@olden-2003](references/bibliography.md#^olden-2003)).
- Set the water-year and threshold conventions before computing any per-year statistic (n-day minima/maxima, Julian date of extremes, pulse counts); changing either changes the values ([@richter-1996](references/bibliography.md#^richter-1996)).
- Prefer L-moment or nonparametric estimators over product-moments for skewed daily flow; CV and skewness are badly biased even in large samples ([@vogel-1994](references/bibliography.md#^vogel-1994); [@bezak-2014](references/bibliography.md#^bezak-2014)).
- Treat sub-daily flashiness and hydropeaking as out of routine scope; compute them only when the record genuinely carries sub-daily resolution, and otherwise cap analysis at daily-and-coarser ([@richter-1996](references/bibliography.md#^richter-1996)).
- Prefer a standardized open implementation over bespoke code for cross-study comparability, and state the implementation's stated limits; load `references/computation-caveats.md` for conventions, estimator and record-length pitfalls, and the TOSSH option ([@gnann-2021](references/bibliography.md#^gnann-2021)).
- Treat regime characterization and model-adequacy scoring as distinct purposes for the same statistic: an FDC percentile read as a regime property lives here; the same percentile used to judge sim-vs-obs fit is a `hydro-model-validation` concern.
- Cite every load-bearing indicator definition or selection claim through `references/bibliography.md`; resolve every `[@key]` there.

## Workflow

1. Frame the decision. State the alternatives or the comparison (baseline vs. altered, historical vs. projected), the risk question, and which facets the decision depends on.
2. Map context to family. Locate the decision on the context→facet map and pick candidate families; load `references/indicator-catalog.md` for definitions and computation notes per family.
3. Reduce to a parsimonious set. Apply the PCA/broken-stick redundancy filter, then the ecological-judgement filter; load `references/selection-guide.md` for the two-filter recipe and stream-type stratification.
4. Compute defensibly. Fix water-year and threshold conventions, prefer L-moment/nonparametric estimators, and check record-length and period dependence; load `references/computation-caveats.md`.
5. Interpret and report. State each indicator's facet, its value or baseline-relative change, and the caveats (baseline window, period dependence, estimator choice).

## Verification

- Check that the reported set spans the facets the decision requires and does not over-sample one facet.
- Verify that regime-alteration indicators name their pre-impact and post-impact windows, and that per-year statistics name their water-year and threshold conventions.
- Check that any subset claimed as non-redundant states the redundancy filter applied and that timing indices survived the ecological-judgement filter.
- Verify that skewed-flow statistics use L-moment or nonparametric estimators, and that each `[@key]` resolves in `references/bibliography.md`.
- Escalate to `climate-stress-testing` for response-surface construction, to `hydro-model-validation` for sim-vs-obs fit questions, and to `skill-maintenance` for scoring or benchmark review.

## Output

- Report the indicator set, each indicator's facet, and its value or baseline-relative change per site/period/scenario.
- Name the conventions fixed (water-year, thresholds, baseline windows) and the estimators used.
- List where the set is complete and where it is thin, and flag the residual risk that indicator choice, not the regime, drives the reported change.

## References

- `references/indicator-catalog.md` — load when defining or computing a named indicator; the five facets and the four families with each index's definition, facet mapping, and typical use.
- `references/selection-guide.md` — load when choosing or reviewing a subset; the PCA/broken-stick redundancy recipe, the two-filter process, stream-type stratification, and the decision-context→facet map.
- `references/computation-caveats.md` — load when computing indicators; resolution, water-year/windowing, skew and estimators, record-length and period dependence, baseline-vs-trend, and the TOSSH implementation option.
- `references/bibliography.md` — load when resolving a `[@key]` to a full APA reference and portable URL.
