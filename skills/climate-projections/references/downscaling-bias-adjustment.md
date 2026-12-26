# Downscaling and bias adjustment

Load when choosing a path from coarse model output to impact scale, choosing or reviewing a bias-adjustment method, or judging whether an existing adjustment is defensible. For delta-change construction (form per variable, dry-month options, windows) use `change-factors.md`.

## Method families

- **Dynamical downscaling** nests a regional climate model (RCM) in a driving GCM or reanalysis. Convection-permitting models (CPMs) run at kilometre scale and resolve convection explicitly [@fosser-2024-cpm](bibliography.md#^fosser-2024-cpm).
- **Statistical approaches** comprise perfect prognosis (transfer functions or analogues calibrated on observed large-scale predictors), bias adjustment (adjusting simulated statistics toward observations over a calibration period), delta change, weather generators, and hybrids and emulators [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- **Bias adjustment** ranges from additive and scaling corrections to quantile mapping; trend-preserving variants and multivariate methods exist [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021). Delta change is not a bias correction: it applies a model change signal to observations [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- **Machine-learning downscaling and emulators** are not covered by this skill's sources; treat claims about their extrapolation to future climates as unassessed.

## Added value

- Do not assume resolution adds value. Added value is most likely where regional processes matter (complex terrain, coasts, urban areas, convection), needs a physical reason, and should be shown with multivariate evaluation, because univariate agreement can come from compensating errors [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Expect CPMs to sharpen summer sub-daily extremes: over the greater Alpine region the CPM ensemble halved the model-uncertainty share of summer hourly precipitation extremes, but not in winter, and the evidence covers one region and one scenario [@fosser-2024-cpm](bibliography.md#^fosser-2024-cpm).
- Read a grid-cell series as an area value, not as an observation at a point in the cell [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## What adjustment assumes and cannot fix

- The crucial assumption is that the model skilfully simulates the processes relevant to the corrected variable, including their change; adjustment cannot overcome model mis-specification [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- Many biases are state-dependent (temperature biases depending on temperature, soil moisture or albedo), against the method's stationarity assumption; judge fitness by process-based evaluation [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Standard adjustment does not correct circulation errors and can give implausible results where weather-type frequency or location is biased; selecting models with low circulation biases can reduce this [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Used as downscaling of a coarse GCM, adjustment adds no sub-grid information, cannot generate local phenomena such as inversions or valley breezes, may inflate extremes and misses sub-grid change (a trend-preserving correction missed about a third of springtime warming in the Sierra Nevada). Use it for downscaling only where sub-grid variation is smooth ([@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)). NEX-GDDP-CMIP6 states the same limit for itself [@thrasher-2022-nex-gddp-cmip6](bibliography.md#^thrasher-2022-nex-gddp-cmip6).

## Trend handling (contested)

Standard quantile mapping is in general not trend preserving; for example, it inflates the trend when the simulated distribution is too narrow. Variants preserve the trend in the mean or per quantile, and preserving quantile trends need not preserve the mean trend [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction). Whether quantile mapping's trend modification corrects state-dependent bias or is an invalid extrapolation is disputed, and some studies found no clear advantage for trend-preserving variants [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

- Decide explicitly whether to preserve or alter the change signal, whether to downscale, and which aspects (marginal, spatial, temporal, multivariate) to correct [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- When the simulated change is not trusted, say that no plausible trend can be given or derive an expert estimate; never present an implausible trend as best knowledge [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- Record the product's trend handling and method version: ISIMIP3BASD preserves trends per quantile, NEX-GDDP-CMIP6 preserves temperature trends through a running mean, and a method version change can alter signal preservation ([@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b); [@thrasher-2022-nex-gddp-cmip6](bibliography.md#^thrasher-2022-nex-gddp-cmip6)).
- Do not try to correct a model's global climate sensitivity with a local adjustment [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).

## Multivariate and compound-event caveats

- Univariate adjustment of several variables can increase bias in a compound indicator; multivariate adjustment necessarily alters the model's temporal sequencing and, in the limit, becomes a multivariate delta change ([@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction)).
- Avoid corrections that break physical consistency, such as the diurnal cycle of precipitation or monsoon onset [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- For compound events, adjust both marginals and dependence, and expect to need far larger samples than for univariate extremes; SMILEs supply them ([@bevacqua-2023-compound](bibliography.md#^bevacqua-2023-compound)).
- Threshold-based indices inherit model and adjustment biases, and there is no general agreement on which method to apply [@ipcc-ar6-wg1-ch12-2021](bibliography.md#^ipcc-ar6-wg1-ch12-2021). Fixed local thresholds amplify model uncertainty because higher-sensitivity models cross them earlier [@lafferty-sriver-2023](bibliography.md#^lafferty-sriver-2023).

## Evaluation

- Cross-validating calibrated marginals is insufficient. Test non-calibrated aspects (interannual variability, spell lengths) in reanalysis-driven and GCM-driven settings [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction).
- Observational uncertainty, the calibration period and internal variability affect calibration and the change signal; cross-validation under multi-decadal variability can reject a valid adjustment or accept an invalid one. Practice reported in AR6: provide raw output alongside adjusted data, keep the target resolution close to the model's, and understand model biases before adjusting [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Downscaling uncertainty

- Downscaling and adjustment choices can contribute substantial local uncertainty; for several precipitation metrics and extremes, differences among downscaled ensembles exceeded the difference between the lowest and highest emission scenarios [@lafferty-sriver-2023](bibliography.md#^lafferty-sriver-2023).
- "Downscaling uncertainty" includes the training observations and period, regridding and method configuration, not only the algorithm; relying on one product risks overconfidence [@lafferty-sriver-2023](bibliography.md#^lafferty-sriver-2023).
- Larger spread after downscaling can be a more complete representation of uncertainty rather than worse information [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Choosing a path

| Situation | Path |
|---|---|
| Regional processes (orography, convection, extremes) shape the change and RCM or CPM output exists | Use the RCM or CPM output; adjust against local observations if absolute values or thresholds matter |
| Only changes in the mean, percentile indices or qualitative statements are needed | Adjustment may be unnecessary [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021) |
| The observed sequence should be kept and only mean shifts matter | Delta change; see `change-factors.md` |
| Projected change in the distribution is the quantity of interest | If the simulated change is trusted, a trend-preserving method; otherwise state that no plausible trend can be given. State and justify the choice [@maraun-2016-bias-correction](bibliography.md#^maraun-2016-bias-correction) |
| A product is already adjusted at source | Follow the re-adjustment rule in `SKILL.md` § Dataset families |
| Only coarse GCM output exists and sub-grid processes matter | Adjustment alone will not add the missing processes; state that limit with the result |
| Local thresholds drive the decision | Compare more than one downscaled product |
