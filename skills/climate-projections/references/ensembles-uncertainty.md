# Ensembles and uncertainty

Load when constructing, selecting, weighting or summarizing a projection ensemble, or judging whether a reported spread represents uncertainty honestly. For which families supply which members, see `datasets.md`; for the framing axis, see `framing-and-products.md`.

## Ensemble types

Multi-model ensembles sample model uncertainty; single-model initial-condition large ensembles (SMILEs) sample internal variability but not structural differences; perturbed-parameter ensembles sample parameter uncertainty within one model and may understate total uncertainty. Many CMIP models share provenance and biases [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021). CMIP and CORDEX are ensembles of opportunity, not designed samples [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).

## The three-way partition

| Source | What it is | When it dominates |
|---|---|---|
| Internal variability | Irreducible chaotic fluctuation, quantifiable from a model's members | Short horizons, small areas, high latitudes, land, extremes, precipitation |
| Model (climate-response) uncertainty | Different responses to the same forcing; reducible in principle | Regional scales over the next decades, with internal variability |
| Scenario uncertainty | Different pathways; a matter of societal choice | Multi-decadal horizons, with model uncertainty |

Sources: [@hawkins-sutton-2009](bibliography.md#^hawkins-sutton-2009); [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition); [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021).

- Use the partition to decide what the ensemble needs: multiple pathways for scenario-dominated questions, multiple realizations of a model for variability-dominated ones *(practice; not source-backed)*.
- For regional precipitation, scenario uncertainty is often small next to model uncertainty, and internal variability alone put two members of one model–scenario pair 1 °C apart in a regional 2081–2100 mean [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).
- The Hawkins–Sutton polynomial method works globally (method bias under 20%) but can misattribute internal variability to model uncertainty at regional scale (up to 50%); prefer SMILE-based forced-response estimates ([@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition); [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021)).
- Downscaling and adjustment add a further source that can exceed the scenario range for local precipitation metrics; see `downscaling-bias-adjustment.md` [@lafferty-sriver-2023](bibliography.md#^lafferty-sriver-2023).

## Internal variability and SMILEs

- A projection from one simulation is affected by internal variability, which for hydrological variables can remain substantial at the end of the century. CMIP and CORDEX archives cannot easily separate it from model uncertainty; SMILEs can, if their variability is realistic [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- Models differ considerably in the magnitude of internal variability, so validate it; SMILEs can also estimate forced changes in variability [@lehner-2020-uncertainty-partition](bibliography.md#^lehner-2020-uncertainty-partition).
- Where no SMILE covers the region, state that internal variability is inferred rather than measured *(practice; not source-backed)*.

## Spread is not the full uncertainty

- Multi-model spread covers only part of model uncertainty: models share structure and miss processes, the multi-model mean can be physically implausible, and opposite plausible regional responses are dampened into "non-robust" ([@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)).
- Historical spread is not a proxy for future spread, and good historical performance does not guarantee good projections [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines).
- Multi-model means and medians mask local extremes and opposing trends; evaluate extremes separately [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines).
- Use storylines conditioned on remote drivers, such as circulation outcomes, where dynamic change diverges between models; thermodynamic change is the more robust part. A storyline complements the range and carries no likelihood ([@shepherd-2018-storylines](bibliography.md#^shepherd-2018-storylines); [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021)).

## Model selection and weighting

- **Fitness for purpose.** Judge models on the processes relevant to the question; general performance tools do not replace purpose-specific evaluation, and a model unfit for accurate regional precipitation may still show changes that cannot be ruled out [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021). Discard models that unrealistically simulate relevant processes while keeping the projection range spanned [@ipcc-ar6-wg1-ch10-2021](bibliography.md#^ipcc-ar6-wg1-ch10-2021).
- **A selection sequence.** EURO-CORDEX selects by availability of boundary data, then plausibility of regional process simulation, then coverage of the range of outcomes, excluding a model only for a major deficiency [@sobolowski-2025-gcm-selection](bibliography.md#^sobolowski-2025-gcm-selection). Process-based filtering followed by a diverse subset that keeps the filtered range has been applied for Europe [@palmer-2023-cmip6-subselection](bibliography.md#^palmer-2023-cmip6-subselection).
- **Sensitivity screening (contested).** AR6 constrains global warming projections with assessed ECS and TCR because some CMIP6 models are too sensitive, but quantities that do not scale with global temperature stay on CMIP6 plus expert judgement [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021). In Europe, regional process filtering removed more low-sensitivity models and shifted the temperature range upward [@palmer-2023-cmip6-subselection](bibliography.md#^palmer-2023-cmip6-subselection), and ISIMIP3b's authors advise against selecting on ECS alone [@frieler-2026-isimip3b](bibliography.md#^frieler-2026-isimip3b). State any screening criterion and its effect on the range; do not prescribe ECS screening.
- **Ensemble size.** Error falls substantially up to about five models, so five is a proposed initial minimum; a case-specific minimum can be found by resampling subsets against an acceptable error [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines). This is a single review's proposal.
- **Outliers.** Excluding outliers removes rare but plausible outcomes, and convergence toward the mean is not evidence of reliability. Exclude for a known deficiency, or show results with and without [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines).
- **Weighting.** No universal robust weighting method exists; AR6 takes one realization per model and the 5–95% range as the likely range, and performance-ranked subsets have sometimes done worse than random ([@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021); [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021)). Weight equally by default and document any weighting in output metadata. Equal weighting still over-weights centres that submit several related models [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines); an institution label supports a sensitivity check for shared origins but is an imperfect proxy for independence *(practice; not source-backed)*.
- **Emergent constraints** need out-of-sample testing, a physical basis and reassessment for each model generation [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

## Construction and traceability rules

- Retain each member's full identity: source model, experiment, variant label (realization, initialization, physics, forcing), grid, version, variable and frequency. The ripf label uniquely keys a CMIP6 member, but `variant_info` can be wrong [@pcmdi-cmip6-data-users](bibliography.md#^pcmdi-cmip6-data-users); products downscale variants other than r1i1p1f1 and one model on two grids [@thrasher-2022-nex-gddp-cmip6](bibliography.md#^thrasher-2022-nex-gddp-cmip6); a CORDEX-CMIP5 driving member was renamed before distribution [@sobolowski-2025-gcm-selection](bibliography.md#^sobolowski-2025-gcm-selection). Record unavailable fields explicitly, keep windows separate from member identity, and assert uniqueness before grouping.
- Pair historical and future records explicitly by compatible member lineage, grid and variable; scenario changes the experiment field, so do not require equality of the whole key. Report unmatched or ambiguous members, exclude them from paired deltas and keep the pairing map *(practice; not source-backed)*.
- Report member and model counts and dropped-member identity beside every aggregate. Member counts differ by model because only one historical member was required [@eyring-2016-cmip6](bibliography.md#^eyring-2016-cmip6), and fewer simulations reach higher warming levels [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021). A cell whose count is lower than its neighbours' marks a member that failed and was absorbed into the mean.
- Do not aggregate across forcing scenarios; that collapses scenario uncertainty into model uncertainty [@ipcc-ar6-wg1-ch1-2021](bibliography.md#^ipcc-ar6-wg1-ch1-2021).

For an equally weighted model-response summary, calculate each historical-to-future change within a matched member, reduce members within each model, then reduce models; several realizations of one model are not several models. For scenario contrasts, use the same models in every scenario compared [@katzenberger-2026-mme-guidelines](bibliography.md#^katzenberger-2026-mme-guidelines); keep per-scenario summaries on their own eligible sets and report the common-set denominator and exclusions.

## Rendering summaries

- Label a model quantile range as ensemble spread, not a confidence interval *(practice; not source-backed)*.
- Judge robustness on significance against internal variability as well as sign agreement; heterogeneous member counts and model interdependence bias agreement estimates, and no significant mean change does not mean no impact [@ipcc-ar6-wg1-ch4-2021](bibliography.md#^ipcc-ar6-wg1-ch4-2021). Report sign agreement as a count with its denominator.
- Render envelopes when the audience needs bounds and per-member lines when it needs member identity or scenario separation; a single central line without a member list cannot be audited *(practice; not source-backed)*.
