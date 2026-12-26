---
name: weather-generation
description: >
  Use when choosing, fitting, perturbing, or validating a stochastic weather generator or synthetic weather ensemble. Covers wet/dry spells, daily extremes, multisite and cross-variable dependence, and multiyear drought persistence in impact studies.
theme: modeling
version: v0.1.0
---

# Weather generation

## Scope

Design and assess synthetic weather sequences for an impact model. Start with the weather pattern that can cause the system to fail. For a carryover reservoir this might be successive dry winters across its supply catchments. For a flood study it might be a spatially coherent storm following several wet days. Specify the variables, temporal resolution, spatial support and duration needed to resolve that pattern.

## Non-goals

Use `climate-stress-testing` to define the stressor domain and performance threshold. Use `climate-projections` for change factors derived from climate-model output. Use `time-series` for a standalone statistical analysis of an observed record. Read the selected implementation's documentation for calls, argument order and file formats.

## Choose a generator

Identify the calibration period, missing intervals, gauge or grid support, wet-day threshold and seasonal cycle. Decide whether observations support estimation at the requested scale. If subdaily storm structure drives failure and only daily totals are available, obtain subdaily evidence or bound the conclusions to daily forcing.

| Candidate | Use it when | Check before adopting |
|---|---|---|
| Seasonally matched block resampling | Observed sequences contain the events of interest. Sampling whole multivariate fields keeps the weather within each block coherent. | Compare results across block lengths. Joins can truncate spells, and unmodified resampling cannot produce a daily event beyond the observed donor values. |
| Nearest-neighbour resampling | The next day's weather depends on the current state. Sample an observed successor jointly across variables or sites. | Inspect donor reuse in rare states and sensitivity to the seasonal window and neighbour count. [@rajagopalan-lall-1999](references/bibliography.md#^rajagopalan-lall-1999) |
| Parametric occurrence–amount model | Wet-day occurrence and wet-day amounts need separate controls. Temperature and other variables can be conditioned on wet/dry state. | Check spell tails, extreme amounts and spatial coherence. Independent single-site fits can misrepresent basin-wide events. [@richardson-1981](references/bibliography.md#^richardson-1981) |
| Hybrid multisite generator | Both daily dependence and low-frequency variability matter. The Steinschneider–Brown approach combines wet/dry transitions, joint analogue resampling and a low-frequency component. | Test daily spells and interannual persistence separately. A short calibration record leaves large uncertainty about multiyear drought. [@steinschneider-brown-2013](references/bibliography.md#^steinschneider-brown-2013) |

For example, the R package weathergenr implements the hybrid approach for gridded weather. For a reservoir study, check whether dry winters coincide across its supply catchments and recur in successive years. A generator could reproduce each catchment's annual variance and still miss both features.

## Validate the baseline

1. Before fitting, specify the decision-critical diagnostics and tolerances in physical or operational units. Reserve contiguous seasons or years for evaluation where record length permits. Report calibration-only checks when independent extremes are scarce.
2. Generate an unperturbed ensemble. Compare observed and simulated statistics with the same calendar, spatial aggregation and event definition. Choose the reference period by the quantity each diagnostic estimates. For a climatological quantity such as a mean, variance, seasonal cycle, wet-day frequency or daily quantile, use the full conditioning record, or the full reserved evaluation block. For a statistic whose sampling distribution depends on record length, such as an annual-maximum record, a longest spell or a worst multiyear deficit, compare against simulated segments that are as long as the observed record. Obtain matched duration by sizing the simulation. Never truncate or subsample the observed record to fit the simulation length: this discards information and changes the target. When the records differ in length, load [record length in comparisons](references/record-length.md). Show the spread across realizations and uncertainty from limited observations. Size the ensemble by stability of the decision metric across independent batches.
3. Test the failure mechanism directly. For drought, compare seasonal totals, consecutive dry years and cumulative deficits over the storage horizon. For floods, compare wet-spell lengths, multi-day basin maxima and simultaneous heavy rainfall across contributing sites. For compound hot–dry events, compare joint exceedance frequency and duration. Also check physical constraints such as nonnegative precipitation and minimum temperature below or equal to maximum temperature.
4. Do not score or rank realizations by their closeness to the observed record. That counts natural variability as error and favours members that repeat history. Judge the ensemble by where each observed statistic falls within the spread across realizations, and describe each realization by its droughts and wet periods relative to the record.
5. Reject or restrict use when a critical property fails. An ensemble that reproduces monthly means but systematically shortens multiyear deficits is unsuitable for evaluating drought carryover. Document the failed diagnostic and the change to the model or decision scope.

## Perturb and deliver

For each scenario, declare the intended change, its units, season and reference baseline. An increase in mean precipitation can arise through wet-day frequency, wet-day intensity or both. Choose the mechanism the experiment calls for. Compare paired baseline and perturbed realizations when a shared random stream or shared sequence is meaningful. Measure the achieved shift, then recheck spell lengths, extremes, spatial coherence and other properties the transformation could alter.

Record the input period and version, generator implementation and settings, random-number algorithm and stream for each realization, scenario mapping, variables, units and calendar. Replay one member independently of execution order. Deliver the baseline acceptance result, achieved perturbations, sampling uncertainty and the properties still untested alongside the ensemble. Frequencies from a deliberately sampled stress-test grid require independent scenario weights before they can represent future probabilities.

## References

- Which sources describe the original daily parametric, analogue and multisite hybrid formulations? [Method sources](references/bibliography.md)
- Which diagnostics need the full observed record, which need matched duration, and how is matched duration obtained? [Record length in comparisons](references/record-length.md)
