# Stage playbook

Per-stage inputs, outputs, and decision points for the five-stage climate stress test. Load when executing a stage. The binding logic — threshold-first framing, hazard/vulnerability separation, late projection overlay — lives in `SKILL.md`; this file expands each stage's mechanics.

## Stage 1 — Decision framing

**Goal:** fix what unacceptable performance means before any climate is touched.

- Define performance metrics with stakeholders — the indicators that measure service delivery (supply reliability, flood damages avoided, hydropower generated, ecological flow) ([@brown-2012](bibliography.md#^brown-2012); [@yates-2015](bibliography.md#^yates-2015)).
- Set acceptability thresholds that separate satisfactory from unacceptable performance (e.g. a 95% supply-reliability standard below which action is warranted). CRIDA frames this as a *critical threshold* — chronic unacceptable performance to avoid, in contrast to a target-performance objective ([@brown-2012](bibliography.md#^brown-2012); [@mendoza-2018](bibliography.md#^mendoza-2018)).
- Prefer metrics that bear a monotonic relationship to the external drivers, so a change in a driver produces a consistent directional change in performance [@mendoza-2018](bibliography.md#^mendoza-2018).
- Adopt or build the system model that maps climate inputs to performance — the decision system model. *Run* it with a model-engine skill (e.g. `wflow`); *validate* its trustworthiness with `hydrologic-modeling`. These are distinct: execution produces the performance values, validation confirms they can be trusted. Establish baseline suitability here; qualification of perturbed responses follows once Stage 2 fixes the domain.
- Treat metric and threshold choice as subjective and stakeholder-led: different actors define failure differently, and metric choice states *which failure type* matters. Legitimacy is a first-class objective alongside robustness ([@fowler-2024](bibliography.md#^fowler-2024); [@mendoza-2018](bibliography.md#^mendoza-2018)).

**Output:** metrics, thresholds, a system model qualified at baseline.

## Stage 2 — Exposure / response surface construction

**Goal:** map how the system responds to imposed changes, independent of their likelihood.

- Screen before building. The DTF's first two phases (Project Screening, Initial Analysis) are exit points ahead of the stress test: leave a climate-insensitive case here, or use the result to size the surface ([@ray-brown-2015](bibliography.md#^ray-brown-2015); [@ray-2019](bibliography.md#^ray-2019)).
- Choose the modeling scope on a continuum: a minimal-scope test perturbs streamflow attributes directly (avoiding rainfall-runoff bias); a climate-axis test perturbs precipitation and temperature through a rainfall-runoff model (more intuitive, more aligned with regulatory expectation). A two-phase approach — minimal-scope to find failure points, then wider-scope checked against that behavior — is recommended [@fowler-2024](bibliography.md#^fowler-2024).
- Span the surface by the stressor axes performance is most sensitive to: mean precipitation and temperature classically, plus seasonality, variability, or low-frequency behavior. Reach beyond mean shifts ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@ray-2019](bibliography.md#^ray-2019); [@culley-2016](bibliography.md#^culley-2016)).
- For each axis, state the case-specific minimum, maximum, increment, and rationale: include the failure boundary or a range wide enough to discover it, check physical plausibility, and balance resolution against run cost. Record the fixed domain before generating perturbations, and confirm the model qualification covers it.
- Choose a forcing method that can vary the stressor while preserving the dependencies that drive system performance. Scaling observed weather preserves its event order. Use `weather-generation` when the experiment needs new sequences or altered persistence. [@fowler-2024](bibliography.md#^fowler-2024) [@mendoza-2018](bibliography.md#^mendoza-2018)
- Balance surface resolution against the computational cost of one model run per state [@culley-2016](bibliography.md#^culley-2016).
- Extend the range beyond the GCM envelope so surprise conditions are not missed ([@brown-2012](bibliography.md#^brown-2012); [@fowler-2024](bibliography.md#^fowler-2024)).

**Output:** a climate response surface — performance evaluated across the exposure space.

## Stage 3 — Vulnerability-domain mapping

**Goal:** read the surface as a decision-relevant map.

- Partition the surface into success and failure domains; the boundary is the failure surface (a line in 2-D, a surface in 3-D) ([@culley-2016](bibliography.md#^culley-2016); [@fowler-2024](bibliography.md#^fowler-2024)).
- Name the vulnerability domain: the combinations of change under which performance becomes unacceptable, *and* the failure mode — which objective breaks and why ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@mendoza-2018](bibliography.md#^mendoza-2018)).
- Expect non-monotonic structure a top-down scan would miss. Snowmelt dynamics can make a system more sensitive to temperature *decreases* than increases; flood and irrigation objectives can fail in opposite directions [@culley-2016](bibliography.md#^culley-2016).
- Treat poor response-surface fit as a diagnostic: climate may have little influence, or its influence may be difficult to characterize [@brown-2012](bibliography.md#^brown-2012). Before recommending an early exit, distinguish low decision sensitivity from inadequate stressor axes, temporal aggregation, or surface representation using available diagnostics. If the cause remains unresolved, qualify the leverage verdict rather than concluding that further climate analysis has no value.

**Output:** vulnerability domains with failure modes; a leverage verdict.

## Stage 4 — Decision-scaling projection overlay

**Goal:** weight the plausibility of vulnerable domains — never identify risk.

- Superimpose the GCM/RCM ensemble on the surface to judge whether Stage-3 domains are plausible. Stochastic analysis identifies risk; projections estimate it ([@brown-2012](bibliography.md#^brown-2012); [@prudhomme-2010](bibliography.md#^prudhomme-2010)).
- Build the overlay points as descriptive historical-to-future change factors, computed under `climate-projections` on the same variables, windows and aggregation as the surface axes. A product already bias-adjusted at source (e.g., ISIMIP3b) can supply them: extracting a change signal is not another bias adjustment. Keep the points as overlay information, never as drivers of the scenario-neutral surface.
- When the case needs changed persistence, storm sequencing or compound dependence that simple factors cannot encode, represent it through the perturbation engine or an adjusted projection series; the projections themselves remain an overlay.
- Weight overlay members equally by default: an undocumented weighting is indistinguishable downstream from a sampling artefact. Record any weighting in the overlay metadata; `climate-projections` owns the general weighting rule.
- Read what fraction of projections cross the failure boundary. The extremes of *climate* space are often not the extremes of *decision* space ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@brown-2012](bibliography.md#^brown-2012)).
- Treat counted ensemble probabilities as subjective weights: projections are not forecasts, skill cannot be calibrated, no true posterior is obtainable [@brown-2012](bibliography.md#^brown-2012).
- Scrutinize a failure point sitting well outside the projection cloud for physical plausibility. Skip the overlay when stressors are non-climatic or poorly represented in GCMs, or when the goal is simply to understand how the system fails [@fowler-2024](bibliography.md#^fowler-2024).
- Set the level of concern that sizes Stage 5. Use CRIDA's Level-of-Concern matrix (future risk × analytical uncertainty), or the DTF's exit after its Climate Stress Test phase, to decide whether conventional planning suffices or risk management is warranted. Plausibility, not probability, is the operative currency ([@ray-brown-2015](bibliography.md#^ray-brown-2015); [@mendoza-2018](bibliography.md#^mendoza-2018); [@manous-2021](bibliography.md#^manous-2021)).

**Output:** plausibility-weighted vulnerability domains; a level-of-concern verdict.

## Stage 5 — Adaptation-robustness evaluation

**Goal:** move from assessment to management.

Score robustness against each option's response surface and the fixed acceptance criteria. Read the Stage-4 projection overlay alongside those scores to discuss plausible futures; do not use projection weights to calculate the robustness matrix.

- Regenerate the response surface per candidate option; a successful intervention shifts the failure boundary, enlarging the acceptable region ([@mendoza-2018](bibliography.md#^mendoza-2018); [@culley-2016](bibliography.md#^culley-2016); [@fowler-2024](bibliography.md#^fowler-2024)).
- Distinguish three ways an option helps (CRIDA): enhancing performance, increasing failure resistance, reducing performance sensitivity. Pathway design additionally needs tipping points, sequencing and a qualified method owner; identify that capability before commissioning it rather than treating static scores as a completed pathway [@mendoza-2018](bibliography.md#^mendoza-2018).
- Evaluate robustness, reliability, and resilience against minimum acceptable service levels — Matalas and Fiering's three R's ([@ray-2019](bibliography.md#^ray-2019); [@manous-2021](bibliography.md#^manous-2021)).
- Push to the limit concept where useful: optimizing operating policy across the exposure space identifies the maximum operational adaptive capacity, beyond which structural upgrades become unavoidable [@culley-2016](bibliography.md#^culley-2016).
- Consider downstream DMDU tools (RDM, robust optimization, dynamic adaptive policy pathways, real options) when simple design adjustments cannot restore robustness. Confirm an available capability and assignment first; otherwise report the gap ([@ray-brown-2015](bibliography.md#^ray-brown-2015); [@ray-2019](bibliography.md#^ray-2019)).

**Output:** robustness-evaluated adaptation options or pathways.
