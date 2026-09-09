# Stage playbook

Per-stage inputs, outputs, and decision points for the five-stage climate
stress test. Load when executing a stage. The binding logic — threshold-first
framing, hazard/vulnerability separation, late projection overlay — lives in
`SKILL.md`; this file expands each stage's mechanics.

## Stage 1 — Decision framing

**Goal:** fix what unacceptable performance means before any climate is touched.

- Define performance metrics with stakeholders — the indicators that measure
  service delivery (supply reliability, flood damages avoided, hydropower
  generated, ecological flow) ([@brown-2012](bibliography.md#^brown-2012); [@yates-2015](bibliography.md#^yates-2015)).
- Set acceptability thresholds that separate satisfactory from unacceptable
  performance (e.g. a 95% supply-reliability standard below which action is
  warranted). CRIDA frames this as a *critical threshold* — chronic unacceptable
  performance to avoid, in contrast to a target-performance objective
  ([@brown-2012](bibliography.md#^brown-2012); [@mendoza-2018](bibliography.md#^mendoza-2018)).
- Prefer metrics that bear a monotonic relationship to the external drivers, so
  a change in a driver produces a consistent directional change in performance
  [@mendoza-2018](bibliography.md#^mendoza-2018).
- Adopt or build the system model that maps climate inputs to performance — the
  decision system model. *Run* it with a model-engine skill (e.g. `wflow`);
  *validate* its trustworthiness with `hydro-model-validation`. These are
  distinct: execution produces the performance values, validation confirms they
  can be trusted across the surface.
- Treat metric and threshold choice as subjective and stakeholder-led: different
  actors define failure differently, and metric choice states *which failure
  type* matters. Legitimacy is a first-class objective alongside robustness
  ([@fowler-2024](bibliography.md#^fowler-2024); [@mendoza-2018](bibliography.md#^mendoza-2018)).

**Output:** metrics, thresholds, a validated system model.

## Stage 2 — Exposure / response surface construction

**Goal:** map how the system responds to imposed changes, independent of their
likelihood.

- Choose the modeling scope on a continuum: a minimal-scope test perturbs
  streamflow attributes directly (avoiding rainfall-runoff bias); a climate-axis
  test perturbs precipitation and temperature through a rainfall-runoff model
  (more intuitive, more aligned with regulatory expectation). A two-phase
  approach — minimal-scope to find failure points, then wider-scope checked
  against that behavior — is recommended [@fowler-2024](bibliography.md#^fowler-2024).
- Span the surface by the stressor axes performance is most sensitive to: mean
  precipitation and temperature classically, plus seasonality, variability, or
  low-frequency behavior. Reach beyond mean shifts ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@ray-2019](bibliography.md#^ray-2019); [@culley-2016](bibliography.md#^culley-2016)).
- Generate perturbed series via the engine. In ascending capability: historic
  scaling, resampling/paleo augmentation, stochastic generation (the recommended
  default). Prefer weather generators over bootstrapping when inter-variable
  relationships matter. Plug in `weathergenr`
  ([@fowler-2024](bibliography.md#^fowler-2024); [@mendoza-2018](bibliography.md#^mendoza-2018)).
- Balance surface resolution against the computational cost of one model run per
  state [@culley-2016](bibliography.md#^culley-2016).
- Extend the range beyond the GCM envelope so surprise conditions are not missed
  ([@brown-2012](bibliography.md#^brown-2012); [@fowler-2024](bibliography.md#^fowler-2024)).

**Output:** a climate response surface — performance evaluated across the
exposure space.

## Stage 3 — Vulnerability-domain mapping

**Goal:** read the surface as a decision-relevant map.

- Partition the surface into success and failure domains; the boundary is the
  failure surface (a line in 2-D, a surface in 3-D) ([@culley-2016](bibliography.md#^culley-2016); [@fowler-2024](bibliography.md#^fowler-2024)).
- Name the vulnerability domain: the combinations of change under which
  performance becomes unacceptable, *and* the failure mode — which objective
  breaks and why ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@mendoza-2018](bibliography.md#^mendoza-2018)).
- Expect non-monotonic structure a top-down scan would miss. Snowmelt dynamics
  can make a system more sensitive to temperature *decreases* than increases;
  flood and irrigation objectives can fail in opposite directions [@culley-2016](bibliography.md#^culley-2016).
- Check the *fit* of the surface as a diagnostic: a poor relationship between
  climate statistics and performance signals that climate has little leverage,
  and that no amount of climate analysis will be decision-relevant [@brown-2012](bibliography.md#^brown-2012).

**Output:** vulnerability domains with failure modes; a leverage verdict.

## Stage 4 — Decision-scaling projection overlay

**Goal:** weight the plausibility of vulnerable domains — never identify risk.

- Superimpose the GCM/RCM ensemble on the surface to judge whether Stage-3
  domains are plausible. Stochastic analysis identifies risk; projections
  estimate it ([@brown-2012](bibliography.md#^brown-2012); [@prudhomme-2010](bibliography.md#^prudhomme-2010)).
- Read what fraction of projections cross the failure boundary. The extremes of
  *climate* space are often not the extremes of *decision* space
  ([@prudhomme-2010](bibliography.md#^prudhomme-2010); [@brown-2012](bibliography.md#^brown-2012)).
- Treat counted ensemble probabilities as subjective weights: projections are
  not forecasts, skill cannot be calibrated, no true posterior is obtainable
  [@brown-2012](bibliography.md#^brown-2012).
- Scrutinize a failure point sitting well outside the projection cloud for
  physical plausibility. Skip the overlay when stressors are non-climatic or
  poorly represented in GCMs, or when the goal is simply to understand how the
  system fails [@fowler-2024](bibliography.md#^fowler-2024).
- Iterate the overlay across candidate options — re-run with and without each
  intervention and read how much of the exposure space each makes acceptable.
  This iteration is what "decision scaling" denotes ([@fowler-2024](bibliography.md#^fowler-2024); [@ray-2019](bibliography.md#^ray-2019)).
- Apply the tiered-effort gate: the DTF's four phases (Project Screening,
  Initial Analysis, Climate Stress Test, Climate Risk Management) each an exit
  point; or CRIDA's Level-of-Concern matrix (future risk × analytical
  uncertainty). Plausibility, not probability, is the operative currency
  ([@ray-brown-2015](bibliography.md#^ray-brown-2015); [@mendoza-2018](bibliography.md#^mendoza-2018); [@manous-2021](bibliography.md#^manous-2021)).

**Output:** plausibility-weighted vulnerability domains; an effort verdict.

## Stage 5 — Adaptation-robustness evaluation

**Goal:** move from assessment to management.

- Regenerate the response surface per candidate option; a successful
  intervention shifts the failure boundary, enlarging the acceptable region
  ([@mendoza-2018](bibliography.md#^mendoza-2018); [@culley-2016](bibliography.md#^culley-2016); [@fowler-2024](bibliography.md#^fowler-2024)).
- Distinguish three ways an option helps (CRIDA): enhancing performance,
  increasing failure resistance, reducing performance sensitivity. Chain options
  into adaptation pathways with tipping points where each action's acceptable
  performance expires [@mendoza-2018](bibliography.md#^mendoza-2018).
- Evaluate robustness, reliability, and resilience against minimum acceptable
  service levels — Matalas and Fiering's three R's ([@ray-2019](bibliography.md#^ray-2019); [@manous-2021](bibliography.md#^manous-2021)).
- Push to the limit concept where useful: optimizing operating policy across the
  exposure space identifies the maximum operational adaptive capacity, beyond
  which structural upgrades become unavoidable [@culley-2016](bibliography.md#^culley-2016).
- Invoke downstream DMDU tools (RDM, robust optimization, dynamic adaptive policy
  pathways, real options) only when simple design adjustments cannot restore
  robustness ([@ray-brown-2015](bibliography.md#^ray-brown-2015); [@ray-2019](bibliography.md#^ray-2019)).

**Output:** robustness-evaluated adaptation options or pathways.
