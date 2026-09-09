---
name: climate-projections
description: >
  Use when climate model projections feed an impact, risk, or adaptation
  analysis. Trigger when CMIP5, CMIP6, CORDEX, ISIMIP, RCP or SSP scenarios,
  global warming levels, downscaling, bias adjustment, quantile mapping,
  change factors, delta-change, or multi-model ensemble spread appear. Invoke
  when choosing a projection dataset family, deciding a bias-adjustment or
  delta-change path, or judging whether an ensemble summary represents
  uncertainty honestly. Not for NetCDF and CRS coding mechanics
  (`python-geospatial`) or formal validation (`hydro-model-validation`).
theme: climate-risk
version: v0.2.0
---

# Climate Projections

## Scope

Domain rules for working with climate model projections: interpreting what a projection is and is not, choosing a dataset family (CMIP5, CMIP6, CORDEX, ISIMIP), deciding a downscaling and bias-adjustment path, deriving impact-ready data such as change factors, and reading ensemble uncertainty honestly. Each link makes assumptions the next inherits; this skill carries the rule for each link plus the checks that catch a broken one.

## Non-Goals

- Use `python-geospatial` for CRS, raster/vector, xarray, and NetCDF/Zarr coding mechanics.
- Use `hydro-model-validation` for deeper observed-vs-modeled validation; this skill stops at sanity-check level.
- Use `climate-stress-testing` to sequence a stress test; this skill supplies the projection link, not the stage order.
- Use `weathergenr` to generate stochastic realizations from change factors.
- Use `wflow` for forcing format conversion, staticmaps, TOML, and engine runs.
- Treat the role/skill boundary as deliverable versus procedure: domain roles own analysis deliverables; this skill supplies projection rules.

## First moves

- Establish whether the question is framed by forcing scenario and time horizon or by global warming level; the two axes subset the archive differently and cannot be mixed in one summary. See `references/framing-and-products.md`.
- Read the catalog entry and confirm dataset family, calendar, longitude convention (0–360 vs −180–180), and native unit before any spatial or temporal operation. See `references/datasets.md`.
- Establish whether the data is raw model output or already bias-adjusted at source; that decides whether a downscaling or bias-adjustment step is still owed. See `references/downscaling-bias-adjustment.md`.
- Verify that the baseline and future windows match the periods the analysis reports.

## Interpreting projections

- Treat a projection as a model response to a prescribed forcing pathway, not as a forecast. A forecast is an initial-value problem whose skill decays in roughly two weeks; a projection is a boundary-value problem conditioned on the scenario, not on the initial state ([@c3s-uls-2021](references/bibliography.md#^c3s-uls-2021); [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021)).
- Read a single member as one realization conditional on a scenario, not as a most-likely future ([@c3s-uls-2021](references/bibliography.md#^c3s-uls-2021); [@c3s-climate-projections](references/bibliography.md#^c3s-climate-projections)).
- Refuse to present a cross-scenario aggregate as a probabilistic statement about future climate. AR6 WG1 records no agreed way to assign probabilities to forcing scenarios ([@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021); [@ipcc-ar6-wg1-ch1-2021](references/bibliography.md#^ipcc-ar6-wg1-ch1-2021)).
- Track which link produced each property of the data in hand. Links interact: a poorly targeted bias adjustment erases an RCM's added value, and one that inflates a trend overrides the model's own change signal ([@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction); [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021)).

## Dataset families

- Use `references/datasets.md` for per-family conventions (CMIP5, CMIP6, CORDEX, ISIMIP2b/3a/3b — frequency, calendar, scenario taxonomy, units, bias-correction status, access).
- Treat CMIP and CORDEX as raw GCM/RCM output: bias adjustment is *not* applied at source, so a downstream step is the norm [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction).
- Treat ISIMIP-distributed forcings as impact-ready: adjustment is done at source against one observational reference (EWEMBI for ISIMIP2b; W5E5 for ISIMIP3), on a fixed 0.5° `proleptic_gregorian` grid whatever the driving GCM used ([@frieler-2017-isimip2b](references/bibliography.md#^frieler-2017-isimip2b); [@lange-2019-isimip3basd](references/bibliography.md#^lange-2019-isimip3basd)).
- Skip ISIMIP3a for future-projection work: it ships observed-climate counterfactuals only. Use ISIMIP3b for SSP-RCP change factors.
- Check that the CMIP6 historical experiment ends 2014, not 2005 — porting an RCP-era CMIP5 baseline window forward silently truncates the comparison.

## Downscaling and bias adjustment

- Match the method family to the gap: dynamical downscaling nests a higher-resolution RCM in a driving GCM and adds regional process detail; statistical downscaling and bias correction match observed statistics at low cost ([@giorgi-2019](references/bibliography.md#^giorgi-2019); [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction)).
- Prefer dynamical downscaling first and bias adjustment second **when both are available**. AR6 WG1 cautions that using bias adjustment *as* statistical downscaling, particularly for coarse GCMs, can substantially misrepresent regional climate change [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- State the assumption bias adjustment actually makes: not that the model is unbiased, but that it skilfully simulates the processes relevant to the corrected variable, *including how those processes change under future forcing*. Structural model error stays unrepaired [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction).
- Treat standard quantile mapping as *not* trend-preserving; choose quantile delta mapping or an ISIMIP3BASD-style method when projected change in the distribution is the quantity of interest ([@cannon-2015-qdm](references/bibliography.md#^cannon-2015-qdm); [@lange-2019-isimip3basd](references/bibliography.md#^lange-2019-isimip3basd)).
- Adjust ISIMIP-distributed forcings zero times. A second pass reapplies a correction the data already carries and breaks the source method's trend preservation ([@lange-2019-isimip3basd](references/bibliography.md#^lange-2019-isimip3basd); [@frieler-2017-isimip2b](references/bibliography.md#^frieler-2017-isimip2b)).
- Use `references/downscaling-bias-adjustment.md` for the family progression, the AR6 added-value assessment, and the path-choice table.

## Change factors

- Read change factors (delta-change) as the simplest member of the statistical family: an observed series modified by a model-derived change signal, conserving the observed sequence and its dependence structure [@maraun-2016-bias-correction](references/bibliography.md#^maraun-2016-bias-correction).
- Apply the decision tree in `references/change-factors.md` before coding. Additive for temperature (`T_fut − T_hist`); multiplicative for precipitation and other non-negative variables (`P_fut / P_hist`).
- Apply a dry-month floor for precipitation ratios and record the chosen floor strategy in output metadata; `references/change-factors.md` Step 3 ranks the three options.
- Compute factors per calendar month, not as an annual mean. Monthly resolution captures the seasonality of warming and precipitation shifts.
- Avoid change factors when decisions are sensitive to changes in dependence structure (storm-track shifts, monsoon onset, compound events) or to day-to-day variability. Route those to a bias-adjusted projection series or a weather generator instead.

## Provider-curated scenario products

- Read a national or provider scenario product as a designed sample spanning a decision space, not as an ensemble whose spread carries a sampling interpretation. KNMI'23's four corner points cross a high or low global warming level with a wet or dry circulation regime [@knmi23-user-report-2023](references/bibliography.md#^knmi23-user-report-2023). See `references/framing-and-products.md`.
- Record that such a product transfers the upstream model, downscaling, and bias-adjustment choices to the provider rather than removing them; cite the provider's documentation instead of inferring [@knmi23-user-report-2023](references/bibliography.md#^knmi23-user-report-2023).
- Treat provider products and raw CMIP/CORDEX/ISIMIP output as complements, and present any ensemble summary as one line of evidence in the AR6 distillation sense, not as the regional answer [@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## Ensembles and uncertainty

- Build ensembles by keeping `(model, scenario, horizon, variable)` explicit for every member, not by collapsing into a single mean.
- Size the ensemble against the uncertainty source that dominates at the lead time and scale in question: model uncertainty and internal variability regionally over the next few decades, scenario uncertainty at multi-decadal leads [@hawkins-sutton-2009](references/bibliography.md#^hawkins-sutton-2009). Use `references/ensembles-uncertainty.md` rather than re-deriving the partition here.
- Do not present multi-model ensemble spread as the full regional uncertainty. AR6 WG1 Ch 10 is explicit that storylines and SMILE-derived internal-variability bounds are needed for low-likelihood, high-impact outcomes ([@ipcc-ar6-wg1-ch10-2021](references/bibliography.md#^ipcc-ar6-wg1-ch10-2021); [@lehner-2020-uncertainty-partition](references/bibliography.md#^lehner-2020-uncertainty-partition)).
- Report member count and dropped-member identity alongside every aggregate; silently dropping members that failed at a horizon overstates ensemble agreement [@lehner-2020-uncertainty-partition](references/bibliography.md#^lehner-2020-uncertainty-partition).
- Avoid aggregating across forcing scenarios: a mean over mixed scenarios collapses scenario uncertainty into model uncertainty.
- Apply ensemble weighting only when the protocol is documented in output metadata; equal weighting is the safer default.

## Plausibility (sanity-check level)

- Verify temperature deltas fall in the plausible regional range — typically 0.5–5 °C at mid-century under SSP-RCP scenarios. Values far outside signal a unit error (K vs °C), a wrong baseline window, or a single-member outlier presented as a multi-model mean [@ipcc-ar6-wg1-ch4-2021](references/bibliography.md#^ipcc-ar6-wg1-ch4-2021).
- Verify precipitation multiplicative deltas stay near published envelopes — most regional summaries fall in `[0.7, 1.4]` at mid-century. Re-check units or the dry-month floor outside that band; `references/change-factors.md` Step 5 carries the thresholds.
- Route deeper observed-vs-modeled validation to `hydro-model-validation`. This skill stops at the sanity-check envelope.

## Verification

- Check that historical and future window definitions match the reported horizons before computing deltas.
- Check that units, calendars, and longitude convention are normalised before grouping or extraction and recorded in metadata; route the mechanics to `python-geospatial`.
- Check that the bias-adjustment status of every input is known and that no input is adjusted twice.
- Check that output dimensions, coordinates, and `(model, scenario, horizon, variable)` keys match downstream expectations.
- Check that ensemble summaries retain member identity and report dropped-member count and identity.
- Apply the plausibility envelope and flag outliers for unit, calendar, or member review.
- Report any skipped framing, calendar, unit, period, or ensemble check, and the residual risk.

## Output

- State the framing axis (scenario × horizon, or global warming level), dataset family, model/scenario/horizon, variables, periods, and the downscaling, bias-adjustment, and change-factor conventions used.
- Report validation status for units, calendars, longitude convention, output metadata, and ensemble traceability.
- State which links of the chain the data has already passed through, and cite the provider's documentation for any link performed at source.
- Hand off coding mechanics to `python-geospatial`, reproducibility to `reproducible-computing`, stage sequencing to `climate-stress-testing`, and deeper validation to `hydro-model-validation`.

## References

- `references/datasets.md` — per-family conventions: frequency, calendar, scenario taxonomy (RCP and SSP-RCP), Tier-1 sets, units, bias-correction status, access path, known gotchas.
- `references/downscaling-bias-adjustment.md` — dynamical versus statistical families, added-value evidence, what bias adjustment assumes, trend preservation, sequencing, path-choice table.
- `references/change-factors.md` — decision tree for additive versus multiplicative deltas, per-variable defaults, dry-month floor strategies, seasonal resolution, and when *not* to use change factors.
- `references/framing-and-products.md` — scenario-versus-warming-level framing, provider corner-point products, AR6 distillation, AI-emulator outlook; consult `references/datasets.md` instead for the RCP/SSP taxonomy and Tier-1 sets.
- `references/ensembles-uncertainty.md` — the three-way uncertainty partition, SMILEs, storylines, traceability and member-accounting rules, and how to render summaries.
- `references/bibliography.md` — portable citation resolver for source-backed climate projection references.

## Common failure modes

| Symptom | Most likely cause | Grounding |
|---|---|---|
| Implausible precipitation change | Divide-by-small dry-month baseline, or rate-vs-depth unit mix | `change-factors.md` Step 3 |
| Shifted spatial subset | Longitude convention mismatch (0–360 vs −180–180) | `datasets.md` |
| Cross-scenario mean read as a likely future | Scenarios aggregated as if probabilities were assignable | Interpreting projections |
| Mixed calendars in aggregates | `noleap` / `360_day` not handled before grouping | `datasets.md` |
| Change signal distorted or flattened | Bias adjustment used as downscaling, or a non-trend-preserving method | `downscaling-bias-adjustment.md` |
| Double bias adjustment | ISIMIP forcing put through a second adjustment | `datasets.md` (ISIMIP rows) |
| Ensemble spread misread as full uncertainty | SMILE / storyline bounds omitted | `ensembles-uncertainty.md` |
| Hidden failed members | Aggregate drops members without reporting count | `ensembles-uncertainty.md` |
