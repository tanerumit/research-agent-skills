---
name: climate-stress-testing
description: >
  Use when designing or sequencing a bottom-up, scenario-neutral climate vulnerability
  assessment of a water system. Trigger when choosing stressor axes or perturbation ranges, decision scaling, CRIDA, the
  Decision Tree Framework, response/exposure surfaces, vulnerability domains,
  or projection plausibility overlays appear. Invoke when ordering the
  framing, perturbation, mapping, overlay, and robustness stages. Not for
  choosing or computing a robustness metric (`robustness-metrics`) or projection
  statistics (`climate-projections`).
theme: climate-risk
version: v0.2.0
---

# Climate Stress Testing

## Scope

Method and orchestration rules for the end-to-end climate stress test of a water-resources system: decision framing with acceptability thresholds, scenario-neutral perturbation of the exposure space, performance mapping into vulnerability domains, the decision-scaling overlay of projections as plausibility weights, and adaptation-robustness evaluation. This skill supplies the stage sequence, the ordering logic that binds the stages, and the rules for the framing, mapping, overlay, and robustness steps that no component skill owns. It is an orchestrator: it sequences component capabilities at fixed plug-in points and does not re-derive their internals.

This skill supplies method rules and the stage contract; `cst-analyst` owns geographic case framing and delivery, while `cst-architect` owns reusable toolbox design, not case decisions or run ownership.

## Non-Goals

- Use `weather-generation` to select the generator and verify baseline weather and achieved perturbations.
- Use `climate-projections` for CMIP/ISIMIP statistics, change factors, and ensemble traceability; this skill consumes the ensemble, it does not compute it.
- Use a model-engine skill (e.g. `wflow`) to run the system model across the surface; do not re-implement model configuration or solving here.
- Use `hydrologic-modeling` to establish that the system model is trustworthy across the surface; do not re-explain calibration objectives.
- Use `time-series` for supporting temporal analysis of inputs and performance series.
- Use `robustness-metrics` to choose and compute the option×scenario metric.
- Treat scenario discovery (PRIM, CART, factor mapping), adaptation-pathway design, and other advanced DMDU methods as uncovered: the portfolio has no owned capability for them. When a case needs one, report the gap with the method and decision it would serve; do not improvise it.

## Orchestration boundary

This skill sequences component capabilities at fixed stages and does not re-explain how they work. Load `references/orchestration-boundary.md` before wiring a component into a stage; its plug-in table maps each stage to the component skill and states what each side owns.

## Operating rules

- Set performance metrics and acceptability thresholds before perturbing anything. Threshold-first ordering is load-bearing: thresholds define the failure boundary that later stages use to partition the climate space and overlay projections. Keep the underlying continuous performance values; regret-based metrics and reliability or resilience measures need them ([@brown-2012](references/bibliography.md#^brown-2012); [@mendoza-2018](references/bibliography.md#^mendoza-2018)).
- Run the five stages in order: framing, exposure-surface construction, vulnerability-domain mapping, decision-scaling projection overlay, adaptation-robustness evaluation. Do not let projections enter before Stage 4.
- Build the exposure surface independent of how likely each change is. Separate the climate-change hazard from the system vulnerability; the tested range is not limited by the probability of those conditions occurring and should extend beyond the GCM envelope ([@brown-2012](references/bibliography.md#^brown-2012); [@prudhomme-2010](references/bibliography.md#^prudhomme-2010)).
- Guide the CST analyst's choice of perturbation bounds from decision-relevant failure points, physical plausibility, and feasible surface resolution; record why each minimum and maximum was selected. The skill supplies selection criteria, while `cst-analyst` fixes the numerical bounds for the case.
- Read the mapped surface as success and failure domains, and name the failure mode — which objective breaks and why — not just the boundary ([@prudhomme-2010](references/bibliography.md#^prudhomme-2010); [@fowler-2024](references/bibliography.md#^fowler-2024)).
- Add projections only as plausibility weighting, never as risk identification. Stochastic analysis (Stages 2-3) identifies risk; the ensemble (Stage 4) weights it [@brown-2012](references/bibliography.md#^brown-2012).
- Build overlay points as descriptive change factors that never drive the scenario-neutral surface. `references/stage-playbook.md` Stage 4 carries the construction and weighting rules.
- Score each option's robustness from its response surface and fixed acceptance criteria, independent of projection weights. Use the Stage-4 overlay when interpreting which scored outcomes lie in plausible futures; its position before Stage 5 is a reading order, not an input dependency for the robustness matrix.
- Treat ensemble-derived probabilities as subjective weights, not true probabilities — projections are not forecasts, so their skill cannot be calibrated [@brown-2012](references/bibliography.md#^brown-2012). The overlay is optional; skip it when stressors are non-climatic or poorly represented in GCMs.
- Apply effort in proportion to level of concern, at two points. Before building the surface, screen with DTF Phases 1-2 to exit climate-insensitive problems or size the run. After the overlay, use the CRIDA Level-of-Concern matrix to size the robustness work ([@ray-brown-2015](references/bibliography.md#^ray-brown-2015); [@mendoza-2018](references/bibliography.md#^mendoza-2018)).
- Evaluate adaptation options by regenerating the surface per option and reading how much of the exposure space each makes acceptable; seek robustness across futures over optimality in one ([@mendoza-2018](references/bibliography.md#^mendoza-2018); [@culley-2016](references/bibliography.md#^culley-2016)).
- Cite a load-bearing method claim through `references/bibliography.md`; resolve every `[@key]` there, not against a repository-local archive.

## Workflow

1. Frame the decision. Set stakeholder-relevant performance metrics and acceptability thresholds; adopt or build the system model. Load `references/stage-playbook.md`.
2. Build the exposure surface. Screen first: exit a climate-insensitive case or size the run. Then choose the modeling scope and stressor axes, and perturb via the engine.
3. Map performance into vulnerability domains. Read success/failure regions and the failure mode; check whether climate has leverage at all.
4. Overlay projections. Superimpose the ensemble to weight the plausibility of vulnerable domains; treat the result as prioritization, not probability. Set the level of concern that sizes Stage 5.
5. Evaluate robustness. Regenerate the surface per adaptation option and score it without projection weights; interpret scores alongside the overlay. If pathways are requested, identify the additional method and owner or report the capability gap; static option scores do not establish a pathway.
6. Verify the assessment's scientific stage outputs and hand off.

## Verification

- Confirm the threshold-first ordering held: metrics and thresholds were fixed before any perturbation.
- Confirm projections entered only at Stage 4 and were used to weight, not identify, risk.
- Confirm each component capability was invoked through its skill rather than re-implemented.
- Confirm the pre-surface screen and the post-overlay level of concern sized the analysis.
- Apply `references/analysis-handoff.md` when commissioning or accepting analytical products; distinguish model qualification, derived-analysis checks, and decision interpretation.
- Hand off case delivery to `cst-analyst` and reusable toolbox design to `cst-architect`.

## Output

- Report the staged result: thresholds and metrics (Stage 1), the response surface (Stage 2), vulnerability domains with failure modes (Stage 3), plausibility-weighted domains (Stage 4), and robustness-evaluated options (Stage 5).
- State which component skills were invoked at which stage, and whether the overlay was applied or skipped.
- State residual risk: the robustness-calibration debate (DTF robustness-forward vs CRIDA tiered-effort-first) is unsettled — surface it rather than resolving it silently.

## References

- Commissioning, producing or accepting surfaces, robustness scores, or projection overlays: `references/analysis-handoff.md`
- Executing a stage: `references/stage-playbook.md`
- Wiring a component skill into a stage: `references/orchestration-boundary.md`
- Reconciling decision scaling, scenario-neutral, DTF, and CRIDA terminology: `references/variants-and-naming.md`
- Resolving a `[@citation-key]` to a full APA reference and portable URL: `references/bibliography.md`
