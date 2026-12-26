# Water and climate claims

Load when the claim concerns a hydrological or climate system: a trend, an attribution, a projection, a model's performance, or the robustness of a decision. Each section lists what most often undermines that kind of claim. Citation keys resolve in `bibliography.md`.

## "There is a trend" or "the regime has changed"

- **Serial correlation.** Positive autocorrelation inflates the significance of standard trend tests [@yue-2002](bibliography.md#^yue-2002). Check that it was tested and handled.
- **Long-term persistence.** A natural process with long memory produces excursions that look like trends, and significance depends heavily on the assumed noise model [@cohn-lins-2005](bibliography.md#^cohn-lins-2005). Ask which null model the test assumed.
- **Record length and endpoints.** Results on records of a few decades are sensitive to the start and end years. Check whether the conclusion survives a shifted window.
- **Many sites.** When many stations or grid cells are tested, some pass by chance, and spatial correlation makes local results cluster. A count or map of locally significant sites needs a field-significance or false-discovery-rate treatment [@wilks-2016](bibliography.md#^wilks-2016).
- **Data homogeneity.** Rating-curve revisions, gauge relocation, instrument changes, and gap filling can create a step or trend with no physical cause.
- **Step or trend.** A trend test on a stepped series, and a change-point test on a trending one, both mislead.

`time-series` owns the tests and their remedies.

## "The change is caused by climate" (attribution)

- **Rival drivers.** Land-use change, abstraction, reservoir regulation, drainage, and urbanization act on the same variables over the same decades. Check that each was examined, not assumed away.
- **Mechanism.** Ask whether the claimed driver changed in the right direction, at the right time, with enough magnitude to explain the response.
- **Counterfactual.** Identify what the comparison is: a paired or reference catchment, a naturalized flow, a model run with the driver removed. A trend alone attributes nothing.
- **Detection is not attribution.** Showing that a change exists does not show its cause.

## "Flows will change by X" (projection)

A projection inherits every link of its chain: emission scenario, climate model, downscaling, bias correction, hydrological model, and any impact or system model. Uncertainty widens along it [@wilby-dessai-2010](bibliography.md#^wilby-dessai-2010).

- **Which links were varied?** A result from one hydrological model and one bias-correction method understates the spread, however many climate models were used.
- **The ensemble is not a probability sample.** Available climate models are an ensemble of opportunity, and many share code and lineage [@tebaldi-knutti-2007](bibliography.md#^tebaldi-knutti-2007); [@knutti-2013](bibliography.md#^knutti-2013). The ensemble spread is not a probability distribution of the future, and model agreement is weaker evidence than it looks.
- **Bias correction.** It can hide model errors, and it assumes present biases persist in a changed climate; some methods alter the simulated change signal [@ehret-2012](bibliography.md#^ehret-2012); [@maraun-2016](bibliography.md#^maraun-2016). Check which method was used and whether its effect on the signal was shown.
- **Transfer of the hydrological model.** A model calibrated on the historical climate is being used outside it. Look for a test on contrasting periods (`hydrologic-modeling`).
- **Baseline and horizon.** Change signals from different baseline periods, horizons, or scenario generations are not comparable without harmonization.
- **Signal against variability.** Compare the projected change with natural variability over the same averaging period before calling it a change.

## "The model performs well"

- **Independent test.** A score from the calibration period is fit, not skill. Look for an evaluation period, and for one unlike the calibration period when the model will be used under change.
- **Benchmark.** A score means little without a reference such as climatology. Thresholds do not transfer between efficiency metrics.
- **What the metric rewards.** A hydrograph-fit score dominated by high flows says little about low flows, timing, or volume.
- **Right for the right reasons.** Many parameter sets and structures fit a discharge record equally well [@beven-2006](bibliography.md#^beven-2006). A good fit does not validate internal states, parameters, or behaviour under other conditions.
- **Observations that are not observations.** Reanalysis, gridded products, remotely sensed estimates, and naturalized flows are themselves model outputs with their own errors.

`hydrologic-modeling` owns the methods for calibration, validation, and transfer.

## "This option is robust" or "the system is vulnerable"

- **Scenario coverage is designed, not sampled.** The share of scenarios in which an option succeeds depends on the ranges and the sampling chosen. It is not a probability of success unless the scenarios carry justified weights.
- **Ranges.** Check why the perturbation ranges were chosen, and whether the conclusion changes when they are widened or narrowed.
- **The metric decides the answer.** Regret, satisficing, and worst-case measures can rank the same options differently. A robustness claim needs the metric and the threshold stated, and ideally a check under another metric (`robustness-metrics`).
- **Robustness does not validate the model.** An option can be robust inside a model that misrepresents the system. Check that the response was examined for plausibility.
- **Values are choices.** Performance thresholds, aggregation across objectives or stakeholders, and the options considered are value judgments. Keep them apart from the modelled consequences.
- **Omitted options.** A conclusion that one option is best holds only among the options compared.

`climate-stress-testing` owns the assessment design.

## Scale and transfer

- A result at one spatial or temporal scale does not carry to another without argument: plot to catchment, catchment to region, annual to event.
- A single basin is a case. Generalizing from it needs a reason the mechanism holds elsewhere.
- Many studies sharing one forcing dataset, one model family, or one basin count as fewer independent lines of evidence than their number suggests.
