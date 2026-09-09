# Downscaling and bias adjustment

Load when choosing between a dynamical and a statistical path from coarse model output to impact scale, when picking a bias-adjustment method family, or when reviewing whether an existing adjustment is defensible. For the delta-change *construction* itself — which form per variable, dry-month floors, seasonal resolution — use `change-factors.md`; this file covers only where delta-change sits inside the method family.

## Why a gap exists

GCMs run at roughly 50–250 km horizontal resolution. Impact models — hydrological models in particular — typically need ≤10 km and often point- or station-scale fidelity ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@c3s-uls-2021](bibliography.md#^c3s-uls-2021)). Two method families close that gap, and they answer different questions: dynamical downscaling adds *process* resolution, statistical post-processing matches *statistics*.

## Dynamical downscaling

- Nest a higher-resolution RCM inside a driving GCM (or reanalysis). The RCM inherits the driver's lateral boundary conditions while resolving regional processes — orography, land-sea contrast, kilometre-scale convection — that the GCM cannot represent [@giorgi-2019](bibliography.md#^giorgi-2019).
- Expect added value where it is assessed: AR6 WG1 Ch 10 assesses *very high confidence* that dynamical downscaling adds value over complex orography and heterogeneous surfaces, and *high confidence* that kilometre-scale simulations improve convection and sub-daily precipitation extremes [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Treat resolution as insufficient on its own. AR6 also notes that increasing resolution does not resolve all biases, and that without the right forcings and feedbacks an RCM inherits its driver's errors ([@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@giorgi-2019](bibliography.md#^giorgi-2019)).
- Read CORDEX as the coordinated form of this family — standard domains, consistent boundary-condition protocols, cross-model comparability. Per-domain conventions are in `datasets.md`.

## Statistical downscaling and bias correction

Post-processes model output to match observed climate statistics, usually at low computational cost. The family runs from simple **delta-change** (an observed series modified by a model-derived change signal), through **linear scaling**, to **quantile mapping** and its variants [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction). Two variants matter operationally:

- **Quantile delta mapping (QDM)** — bias-corrects quantiles *while* preserving the model-projected change in those quantiles [@cannon-2015-qdm](bibliography.md#^cannon-2015-qdm).
- **ISIMIP3BASD** — trend-preserving parametric quantile mapping built on that change-preservation logic; the method behind ISIMIP-distributed forcings [@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd).

Read this progression as increasing complexity and increasing fidelity to the projected change signal, not as a required sequence of steps.

## What the adjustment assumes, and what it cannot fix

- State the assumption correctly: bias adjustment does **not** assume the model is unbiased. It assumes the model skilfully simulates the processes relevant to the variable being corrected, *including how those processes change under future forcing* [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction). That is the assumption to test against — and it is violable, which is why the choice is a judgement rather than a default.
- Accept that bias correction cannot repair structural model error. A model that misrepresents the governing process cannot be corrected into representing it [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- Treat standard quantile mapping as *not* trend-preserving. Corrections calibrated on day-to-day variability are extrapolated to long-term forced trends, which can inflate or distort the climate-change signal in inflated-variance distributions [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction). Choose QDM or an ISIMIP3BASD-style method when the projected change in the distribution is the quantity of interest ([@cannon-2015-qdm](bibliography.md#^cannon-2015-qdm); [@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd)).

## Sequencing the two families

- Prefer dynamical downscaling first and bias adjustment second **when both are available**. AR6 WG1 cautions that using bias adjustment *as* statistical downscaling — particularly for coarse GCMs — can lead to substantial misrepresentation of regional climate change [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Guard the interaction between links. An RCM's added value can be erased by a poorly targeted bias adjustment, and an adjustment that inflates a trend can override the model's actual climate-change signal ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)).
- Adjust ISIMIP-distributed forcings zero times. The adjustment is performed at source by the protocol maintainers against a single observational reference — EWEMBI for ISIMIP2b, W5E5 for ISIMIP3 — and a second pass reapplies a correction the data already carries, breaking the trend-preservation property of the original method ([@frieler-2017-isimip2b](bibliography.md#^frieler-2017-isimip2b); [@lange-2019-isimip3basd](bibliography.md#^lange-2019-isimip3basd)).
- Record which link produced which property. Downstream consumers cannot infer from a file whether it has been downscaled, adjusted, both, or neither; state it in metadata alongside the reference dataset used.

## Choosing a path

| Situation | Path |
|---|---|
| Regional process detail matters (orography, convection, extremes) and an RCM ensemble exists | Dynamical downscaling, then bias adjustment against the local observation base |
| Impact model needs consistent multi-sector forcing and the ISIMIP variable shortlist suffices | Consume ISIMIP-distributed forcings directly; add no adjustment |
| Decision rests on long-term mean shifts and the observed sequence should be conserved | Delta-change construction — see `change-factors.md` |
| Projected change in the *distribution* (quantiles, extremes) is the quantity of interest | QDM or an ISIMIP3BASD-style trend-preserving method |
| Only a coarse GCM is available and no RCM exists | Proceed with statistical methods, and record the AR6 caution that this substitutes adjustment for downscaling |

## References

Resolve citation keys in `bibliography.md`.
