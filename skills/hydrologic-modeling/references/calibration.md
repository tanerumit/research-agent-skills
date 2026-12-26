# Calibration design

Load when designing or reviewing a calibration, choosing an objective, or judging whether fitted parameters are identifiable or transferable. For Wflow parameter files, see `wflow`. Citation keys resolve in `bibliography.md`.

## Design before optimizing

Fix these before the first optimizer run, and report them with the result:

- **Observations.** Screen the discharge record for rating-curve changes, regulation, and gaps. Calibrating to regulated flow with a model of natural runoff fits the operations into the soil.
- **Periods.** Calibration, evaluation, and warm-up, chosen before fitting.
- **Parameters and bounds.** Which parameters are free, and the physical reason for each bound.
- **Objective.** One or several, tied to the decision's flow range.
- **Test.** The independent check the calibrated model must pass, and what counts as passing.

## Periods and warm-up

- Hold out an evaluation period the optimizer never sees. Report calibration and evaluation scores separately; an in-sample score is not the model's skill.
- Discard a warm-up from the objective and from every reported score. Its length depends on the slowest store: about a year for a conceptual model, longer where groundwater or large reservoirs carry memory. Check by starting from two different initial states and finding where they converge.
- Record length matters less than record content. A classic study found about eight years of daily data sufficient for stable parameters, with wet years carrying most of the information [@yapo-1996](bibliography.md#^yapo-1996). A calibration period that lacks the conditions of interest cannot constrain the parameters that govern them.

## What to calibrate

- Run a sensitivity screen first. Fix parameters the objective does not respond to at defensible values; leaving them free adds equifinality without adding fit.
- A parameter that settles on a bound is a finding. Look for a forcing bias, a missing process, or a data error before widening the bound.
- For a distributed model, calibrate a small number of multipliers or transfer-function coefficients on a priori parameter maps, not individual cells. Maps derived from soil and land data through transfer functions can give usable Wflow SBM simulations with no calibration [@imhoff-2020](bibliography.md#^imhoff-2020); start there and calibrate only what the evaluation shows is needed.
- Correct a forcing bias in the forcing. A parameter that absorbs it will be wrong under every scenario that changes the forcing.

## Objective

| Objective | Emphasizes | Caution |
|---|---|---|
| NSE | High flows and timing | Minimizing squared error underestimates flow variability [@gupta-2009](bibliography.md#^gupta-2009) |
| KGE | Correlation, bias, and variability together | Inspect the three components; a score alone hides which one failed |
| NSE on inverse or log flows | Low flows | Needs a stated treatment of zero flows |
| Bias or volume error | Water balance | Says nothing about timing |
| Signature errors (FDC segments, runoff ratio) | Named processes | Loses timing; combine with a time-domain objective |

- For low-flow decisions, NSE on inverse-transformed flows is better suited than NSE on log flows [@pushpalatha-2012](bibliography.md#^pushpalatha-2012). Avoid KGE on log-transformed flows: the score becomes unit-dependent and numerically unstable [@santos-2018](bibliography.md#^santos-2018).
- One objective cannot serve every flow range. Where the decision spans several, use a multi-objective calibration and choose from the trade-off set with a stated rule [@efstratiadis-koutsoyiannis-2010](bibliography.md#^efstratiadis-koutsoyiannis-2010).
- Signature-based diagnostics tie a misfit to a process, such as the mid-segment slope of the flow duration curve to storage release [@yilmaz-2008](bibliography.md#^yilmaz-2008). Use them to decide what to change, not only to score.

## Search

Use a global search (differential evolution, SCE-UA, DDS) and repeat it from several seeds. Parameter surfaces of rainfall-runoff models have many local optima, so a single local run reports where it started. Use a local optimizer only to refine a global result. Agreement across seeds on the objective but not on the parameters is evidence of equifinality, not of convergence.

## Equifinality

Many parameter sets, and many structures, reproduce a discharge record about equally well [@beven-2006](bibliography.md#^beven-2006). Consequences:

- Do not read a fitted parameter value as a physical property without an identifiability check: the spread of that parameter across near-optimal sets, and its correlation with the others.
- Keep a set of acceptable parameter sets, not only the optimum, when scenario conclusions could depend on the choice. Propagate the set and report the spread of the decision quantity.
- Extra observations (snow cover, groundwater level, evaporation, interior gauges) reduce equifinality more than a longer discharge record does.
- Reserve formal predictive intervals for decisions that need them. They require an explicit error model; an informal acceptance threshold produces a sensitivity range, and should be labelled so.

## Transfer to changed conditions

A split-sample pass shows the model holds under conditions like its calibration period. It does not show the model holds under a different climate. The hierarchical scheme of [@klemes-1986](bibliography.md#^klemes-1986) matches the test to the intended use:

| Intended use | Test |
|---|---|
| Same catchment, similar conditions | Split-sample: calibrate on one period, evaluate on another |
| Same catchment, changed climate or land use | Differential split-sample: calibrate on periods of one kind, evaluate on the contrasting kind |
| Ungauged catchment, similar conditions | Proxy-basin: calibrate on one catchment, evaluate on a similar one |
| Ungauged catchment, changed conditions | Proxy-basin differential split-sample |

For a stress test or climate study, run the differential split-sample: calibrate on the wetter or cooler years and evaluate on the drier or warmer years, and the reverse. What the evidence shows:

- Performance degrades as the climate of the evaluation period departs from that of the calibration period, with volume bias growing with the rainfall difference [@coron-2012](bibliography.md#^coron-2012).
- Models calibrated on 20 years or more remained usable where mean annual rainfall was no more than about 15% lower or 20% higher than in the calibration period [@vaze-2010](bibliography.md#^vaze-2010). Treat scenarios beyond such a range as extrapolation and say so.
- Calibrated parameters drift with climate across decades, snow and soil-moisture parameters in particular, which biases simulated change when they are held fixed [@merz-2011](bibliography.md#^merz-2011).
- Part of the apparent failure is the calibration method: parameter sets that perform in both wet and dry periods often exist but are not found by a single least-squares objective. A multi-objective search over contrasting periods can find them [@fowler-2016](bibliography.md#^fowler-2016).

Report the differential test alongside any scenario result. Where it was not run, state that transfer is unverified and bound the claims accordingly.

## Review checklist

- Periods, warm-up, free parameters, bounds, and objective are stated and were fixed before fitting.
- Evaluation scores are reported separately and compared with a benchmark (`validation.md`).
- No free parameter sits on a bound without an explanation.
- The search was repeated; parameter spread across near-optimal sets is reported.
- The independent test matches the intended use, and its result is reported.
