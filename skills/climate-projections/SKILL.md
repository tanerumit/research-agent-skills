---
name: climate-projections
description: >
  Use when working with climate model projections: scenarios (RCP, SSP, CMIP7)
  and global warming levels, projection versus prediction, uncertainty sources
  and ensemble spread, model selection and weighting, downscaling and bias
  adjustment, change factors (delta change), or CMIP, CORDEX, ISIMIP,
  NEX-GDDP and national scenario datasets. Invoke when checking calendars,
  units, member identity or plausibility of projection-derived data, or what
  projections can support when read against a stress-test surface. Not for
  overlay construction or scenario-neutral design (`climate-stress-testing`),
  NetCDF and CRS coding (`python-geospatial`), or validation against
  observations (`hydrologic-modeling`).
theme: climate-risk
version: v0.3.0
---

# Climate Projections

## Scope

Domain knowledge for climate model projections: framings, uncertainty, model selection, downscaling and bias adjustment, change factors, and the ensembles and datasets in use. Each link in the chain passes assumptions to the next; these rules catch a broken link. Rules marked *(practice; not source-backed)* are owner practice that no cited source states.

## Non-Goals

- Use `climate-stress-testing` for stress-test sequencing, overlay construction, scenario-neutral surfaces and overlay weighting; this skill supplies projection data and its interpretation limits.
- Use `python-geospatial` for CRS, raster/vector, xarray, NetCDF/Zarr, regridding and calendar-conversion mechanics.
- Use `hydrologic-modeling` for observed-versus-modelled validation.
- Use `scientific-workflows` for provenance contracts; this skill owns the climate meaning of windows, members and changes.
- Use `weather-generation` to construct and test synthetic realizations under specified changes, and `wflow` for forcing conversion and runs.

## First moves

- Establish the framing axis: scenario × time horizon, or global warming level (GWL). They subset the archive differently and cannot be mixed in one summary *(practice; not source-backed)*. See `references/framing-and-products.md`.
- Use the commissioned baseline, state it and test the result's sensitivity to it; there is usually no perfect baseline. Historical-experiment end years (CMIP6 2014, CMIP7 2021) bound a scenario-independent baseline but do not prescribe it ([@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@dunne-2025-cmip7](references/bibliography.md#^dunne-2025-cmip7)).
- For a GWL framing, state the window length and crossing rule: AR6 itself uses both 20- and 21-year windows [@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- Identify the product, its version and licence, and whether it is raw model output or adjusted at source; adjustment-method versions can change whether the signal is preserved [@frieler-2026-isimip3b](references/bibliography.md#^frieler-2026-isimip3b). Load `references/datasets.md` for the family's resolution, scenarios, access and licence.
- Read calendar, units and longitude convention from each file's attributes before any spatial or temporal operation; do not assume them from the family *(practice; not source-backed)*.

## Interpreting projections

- Treat a projection as the response to prescribed forcing; a prediction is also constrained by the observed initial state, and initialized decadal predictions matter only in the near term ([@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021)).
- Attach no likelihood to a scenario, and never present a cross-scenario aggregate as a probabilistic statement. Do not call a no-policy scenario "business as usual" ([@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@van-vuuren-2026-scenariomip-cmip7](references/bibliography.md#^van-vuuren-2026-scenariomip-cmip7)).
- The plausibility of SSP5-8.5 is contested: label its use as a high-end or stress case and disclose the choice without asserting a likelihood either way ([@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@schwalm-2020-rcp85](references/bibliography.md#^schwalm-2020-rcp85)). See `references/framing-and-products.md`.
- A GWL does not fix regional climate: aerosols, transient versus stabilized warming and overshoot change the regional response [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- Read a single member as one realization: internal variability can mask or enhance a regional trend for more than 20 years [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- Track which link produced each property of the data. Uncertainty can accumulate along the chain, and an adjustment that modifies the trend replaces part of the model's signal with the method's; record which link did it [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Dataset families

- Treat CMIP and CORDEX archives as raw model output; ISIMIP3b and NEX-GDDP-CMIP6 are bias-adjusted at source, each against a single observational reference ([@frieler-2026-isimip3b](references/bibliography.md#^frieler-2026-isimip3b); [@thrasher-2022-nex-gddp-cmip6](references/bibliography.md#^thrasher-2022-nex-gddp-cmip6)).
- Consume a product adjusted at source directly; justify any further correction and check its effect on the source method's preserved signal *(practice; not source-backed)*. Extracting a descriptive change signal from it is not a further adjustment.
- Cite datasets with version or download date and follow their terms of use [@pcmdi-cmip6-data-users](references/bibliography.md#^pcmdi-cmip6-data-users).

## Downscaling and bias adjustment

- State the assumption bias adjustment makes: not that the model is unbiased, but that it skilfully simulates the processes relevant to the corrected variable, including their change. It cannot repair structural error, and biases are often state-dependent ([@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021)).
- Do not use bias adjustment alone to downscale coarse GCM output where sub-grid processes shape the change signal; prefer RCM or convection-permitting output. Bias adjustment adds no sub-grid information and can modify trends and local extremes [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Make trend handling an explicit, justified choice and record it with the method version. Standard quantile mapping is not trend preserving, and whether its trend modification is a valid correction is contested [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Adjustment may be unnecessary when only qualitative statements, changes in the mean or percentile-based indices are used; it matters most for non-linear impact models and absolute thresholds [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Evaluate an adjustment on aspects it did not calibrate, such as interannual variability and spell lengths [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction).
- Compare more than one downscaled product when local thresholds drive the decision: downscaling choices can contribute more spread than the scenario range for precipitation metrics [@lafferty-sriver-2023](references/bibliography.md#^lafferty-sriver-2023).
- Load `references/downscaling-bias-adjustment.md` for the method taxonomy, multivariate and compound-event caveats, and a path-choice table.

## Change factors

- Use delta change only where the observed sequence and its spatial, temporal and multivariate dependence can be assumed unchanged; it cannot alter them [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction). When the decision depends on changing persistence, sequencing or compound dependence, use an adjusted projection series or a weather generator.
- Apply additive factors to temperature and multiplicative factors to precipitation and other positive variables ([@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction); [@frieler-2026-isimip3b](references/bibliography.md#^frieler-2026-isimip3b)).
- Compute factors per calendar month, and floor dry-month precipitation ratios, recording the strategy in output metadata *(practice; not source-backed)*.
- Load `references/change-factors.md` before coding factors: per-variable forms, dry-month options, window contract and variance semantics.

## Model selection

- Select models for process-based fitness for the question: discard models that misrepresent the processes that drive the regional change, while keeping the projection range spanned ([@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@sobolowski-2025-gcm-selection](references/bibliography.md#^sobolowski-2025-gcm-selection)). General performance metrics do not replace purpose-specific evaluation [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- State any climate-sensitivity screening and its effect on the range, and do not screen on ECS alone for regional impacts. Screening "hot" models is contested: AR6 constrains global warming with assessed ECS, while regional process filtering in Europe favoured higher-sensitivity models ([@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021); [@palmer-2023-cmip6-subselection](references/bibliography.md#^palmer-2023-cmip6-subselection); [@frieler-2026-isimip3b](references/bibliography.md#^frieler-2026-isimip3b)).
- Load `references/ensembles-uncertainty.md` for ensemble size, outliers and weighting.

## Ensembles and uncertainty

- Key members by full identity, including the variant label (ripf), grid and version, never by model name: labels differ across products and have been renamed between archives ([@pcmdi-cmip6-data-users](references/bibliography.md#^pcmdi-cmip6-data-users); [@thrasher-2022-nex-gddp-cmip6](references/bibliography.md#^thrasher-2022-nex-gddp-cmip6); [@sobolowski-2025-gcm-selection](references/bibliography.md#^sobolowski-2025-gcm-selection)).
- Report member and model counts and dropped-member identity beside every aggregate: fewer simulations reach higher warming levels, and comparisons across scenarios need a common model set ([@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021); [@katzenberger-2026-mme-guidelines](references/bibliography.md#^katzenberger-2026-mme-guidelines)).
- Size the ensemble for the dominant uncertainty source: model and internal variability over a decade or two regionally, model and scenario over many decades; internal variability weighs more for small areas, extremes and precipitation ([@hawkins-sutton-2009](references/bibliography.md#^hawkins-sutton-2009); [@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021)).
- Do not present multi-model spread as the full uncertainty; the multi-model mean can be physically implausible. Use SMILEs or storylines for internal variability and tails ([@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021)).
- Do not aggregate across forcing scenarios; a mixed-scenario mean mixes scenario and model uncertainty. Weight models equally by default and document any weighting: no universal robust weighting method exists [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021).

## Provider-curated scenario products

- Read a national product such as KNMI'23 as a designed sample spanning a decision space, not as an ensemble whose spread has a sampling interpretation. The provider holds the model, downscaling and adjustment choices, so cite its documentation, and translate its baseline before comparing with AR6 warming levels [@knmi23-user-report-2023](references/bibliography.md#^knmi23-user-report-2023).
- Present any ensemble summary as one line of evidence, distilled for the user's context [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Sanity checks

Before passing deltas downstream, run `references/change-factors.md` Step 5 *(practice; not source-backed)*.

## Verification

- Requested and effective windows are recorded and match the reported horizons.
- Aggregation is native calendar-aware with duration weights; calendars are converted only when a consumer requires it, with explicit alignment and accumulation semantics (mechanics in `python-geospatial`).
- Historical and future records are paired explicitly, and member keys are unique.
- Any skipped framing, calendar, unit, period or ensemble check is reported with its residual risk.

## Output

- State the framing axis, dataset family, product version and licence, models, members, scenarios, horizons, or warming levels with their window length and crossing rule, variables, baseline and future windows, and the downscaling, adjustment and change-factor conventions.
- State which links of the chain the data has passed through, and cite provider documentation for links performed at source.

## References

- What does a projection term mean? `references/glossary.md`
- Which families exist, and what are their resolution, scenarios, adjustment status, access and licence? `references/datasets.md`
- Which downscaling or adjustment path fits, and what can it not fix? `references/downscaling-bias-adjustment.md`
- Which change-factor form, floor and window apply? `references/change-factors.md`
- How are scenarios named, how is a warming level computed, and how is a national product read? `references/framing-and-products.md`
- How is uncertainty partitioned, and how are models selected, counted and weighted? `references/ensembles-uncertainty.md`
- Where does a citation key resolve? `references/bibliography.md`

## Common failure modes

| Symptom | Most likely cause | Grounding |
|---|---|---|
| One downscaled product read as the full range | Downscaling uncertainty not sampled | `downscaling-bias-adjustment.md` |
| Shifted spatial subset | Longitude convention mismatch (0–360 vs −180–180) | `datasets.md` |
| Mixed calendars in aggregates | Model calendars not handled before grouping | `datasets.md` |
| Change signal distorted or flattened | Bias adjustment used as downscaling, or untracked trend handling | `downscaling-bias-adjustment.md` |
| GWL results disagree between products | Different window length or crossing rule | `framing-and-products.md` |
| Same model, different run | Member relabelled between archives, or keyed by model name | `ensembles-uncertainty.md` |
| Range shifted without explanation | Silent sensitivity-based screening | `ensembles-uncertainty.md` |
| Aggregate counts differ between cells | A member failed for one horizon or variable and was absorbed | `ensembles-uncertainty.md` |
