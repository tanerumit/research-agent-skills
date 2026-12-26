---
name: hydrologic-modeling
description: >
  Use when choosing, calibrating, validating, or interpreting a hydrological
  model, whatever the engine. Trigger when model structure or complexity,
  lumped versus distributed, time step, calibration design, objective
  functions, split-sample tests, equifinality, warm-up, gauge alignment,
  hydrographs, FDCs, NSE/KGE/log-NSE/bias, or stress-test plausibility
  appear. Invoke before decision-support conclusions from model output. Not
  for engine mechanics (`wflow`), building a model instance
  from data (`hydromt`), or selecting streamflow-regime indicators for a
  decision, where an FDC percentile or signature characterizes the regime
  rather than model fit (`hydro-indicators`).
theme: modeling
version: v0.2.2
---

# Hydrologic Modeling

## Scope

Engine-independent judgment across the life of a hydrological model: choosing a structure that fits the decision, designing calibration, validating outputs against observations, and deciding how far the model can be trusted under changed conditions. Each phase has one rule in this body and one reference that carries the method.

## Non-Goals

- Use `wflow` for Wflow configuration, execution, and debugging.
- Use `hydromt` for assembling or updating a model instance from data catalogs.
- Use `hydro-indicators` for choosing the indicators a decision is judged by.
- Use `climate-projections` for projection statistics and change factors, and `weather-generation` for stochastic realizations or perturbations.
- Use `time-series` for generic temporal statistics: stationarity, trend, change points.
- Use `testing-policy` for software verification scope; this skill selects hydrological methods.
- Use `data-visualization` for figure design, and `python-plotting` or `ggplot2` for plotting code, once the diagnostics are chosen.
- Roles own deliverables; this skill supplies the hydrological rules they apply.

## Phases

Enter at the phase the task is in. Earlier phases still constrain later ones: a validation verdict depends on what the model was calibrated for, so recover those choices before judging output.

### 1. Purpose and structure

State the decision the model serves before choosing or accepting a structure: the variable, location, time scale, flow range, and the change the model must respond to. Choose the simplest structure that represents the processes the decision depends on, and record why. For a scenario or stress-test study, confirm that each perturbed driver reaches the simulated response through a process the structure contains.

Load `references/structure-choice.md` when selecting a structure, time step, or spatial discretization, or when reviewing whether an inherited model suits a new question.

### 2. Calibration

Design the calibration before running an optimizer: the periods, warm-up, calibrated parameters and their bounds, objective, and the independent test the result must pass. Hold out data the optimizer never sees. Match the objective to the decision's flow range, and match the test to the intended use: a model meant for a drier or warmer future is tested on a period that differs from its calibration period in that direction.

Load `references/calibration.md` when designing or reviewing a calibration, choosing an objective, or judging whether fitted parameters are identifiable or transferable.

### 3. Validation

These four checks come first because each failure produces plausible numbers:

1. **Gauge identity.** Confirm the mapping between observation stations and simulated output locations before trusting any metric.
2. **Time alignment.** Align observed and simulated time axes explicitly, never by row order; record time zone, calendar, and aggregation.
3. **Units.** Check units before computing metrics; volume versus rate is the common trap.
4. **Baseline.** Name the baseline for scenario comparison: observed flow or the unperturbed simulation. The two answer different questions and are not interchangeable.

Then judge with several diagnostics, not one scalar score, and against a benchmark. Keep calibration fit, independent validation performance, and scenario response as three separate kinds of evidence.

Load `references/validation.md` before computing or interpreting metrics, choosing diagnostics, or writing a validation verdict.

### 4. Scenario use

Check the direction and rough magnitude of each scenario response for physical plausibility before presenting vulnerability conclusions. Match the strength of a decision claim to the evidence that the model transfers beyond its calibrated conditions and to the uncertainty actually explored; qualify or withhold a claim that rests on a single parameter set, a single structure, or conditions far outside the calibration record.

`references/calibration.md` § Transfer to changed conditions gives the tests and the evidence on where transfer breaks down.

## Verification

- The purpose statement and the structure rationale exist and agree with each other.
- Calibration and evaluation periods, warm-up, objective, and bounds are reported; scores are reported separately for each period.
- The four validation checks above were made, and metrics share one valid time window.
- Units accompany every plotted or tabulated value, and plots show enough context to inspect timing, seasonality, and extremes.
- Scenario comparisons use one named baseline.
- Report every skipped check and the residual risk it leaves.

## Output

- State the decision served, the structure and why, and the calibration design.
- State the observed and simulated variables, gauge mapping, periods, metrics, benchmark, baseline, diagnostics, and verdict.
- Separate calibration fit, validation performance, and scenario-response evidence.
- Route Wflow execution problems to `wflow` and forcing or change-factor questions to `climate-projections`.

## References

- Selecting or reviewing structure, complexity, time step, or spatial discretization: `references/structure-choice.md`
- Designing or reviewing a calibration, objective, split, identifiability, or transfer to changed conditions: `references/calibration.md`
- Computing or interpreting metrics, or writing a verdict: `references/validation.md`
- Tracing a source cited in the other references: `references/bibliography.md`
