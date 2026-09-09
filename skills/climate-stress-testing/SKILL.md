---
name: climate-stress-testing
description: >
  Use when sequencing a bottom-up, scenario-neutral climate vulnerability
  assessment of a water system. Trigger when decision scaling, CRIDA, the
  Decision Tree Framework, response/exposure surfaces, vulnerability domains,
  or projection plausibility overlays appear. Invoke when ordering the
  framing, perturbation, mapping, overlay, and robustness stages.
theme: climate-risk
version: v0.1.0
---

# Climate Stress Testing

## Scope

Method and orchestration rules for the end-to-end climate stress test of a water-resources system: decision framing with acceptability thresholds, scenario-neutral perturbation of the exposure space, performance mapping into vulnerability domains, the decision-scaling overlay of projections as plausibility weights, and adaptation-robustness evaluation. This skill supplies the stage sequence, the ordering logic that binds the stages, and the rules for the framing, mapping, overlay, and robustness steps that no component skill owns. It is an orchestrator: it sequences component capabilities at fixed plug-in points and does not re-derive their internals.

This skill supplies method rules and the stage contract; the `cst-architect` role owns stress-test design decisions and basin-run deliverables (the role/skill boundary — see `role-design`).

## Non-Goals

- Use the `weathergenr` engine for perturbation and weather-generation internals; do not re-derive generator structure here.
- Use `climate-projections` for CMIP/ISIMIP statistics, change factors, and ensemble traceability; this skill consumes the ensemble, it does not compute it.
- Use a model-engine skill (e.g. `wflow`) to run the system model across the surface; do not re-implement model configuration or solving here.
- Use `hydro-model-validation` to establish that the system model is trustworthy across the surface; do not re-explain calibration objectives.
- Use `time-series` for supporting temporal analysis of inputs and performance series.
- Treat DMDU method theory in general (RDM, info-gap, real options) as out of scope beyond its invocation inside the robustness stage; hand off to a dedicated DMDU skill for those internals.

## Orchestration boundary

This skill sequences component capabilities at fixed stages and does not re-explain how they work. Load `references/orchestration-boundary.md` before wiring a component into a stage.

| Stage | Capability invoked | Component skill |
|---|---|---|
| 1-2 | run the system model that maps climate inputs to performance | model-engine skill (e.g. `wflow`) |
| 1-2 | establish the system model is trustworthy across the surface | `hydro-model-validation` |
| 2 | perturbation engine — stochastic generation, change factors | `weathergenr` |
| 4 | GCM/RCM ensemble, change-factor extraction | `climate-projections` |
| 3, 5 | supporting temporal analysis | `time-series` |

## Operating rules

- Set performance metrics and acceptability thresholds before perturbing anything. Threshold-first ordering is load-bearing: thresholds make performance binary, which is what lets later stages partition the climate space and overlay projections against a sharp boundary ([@brown-2012](references/bibliography.md#^brown-2012); [@mendoza-2018](references/bibliography.md#^mendoza-2018)).
- Run the five stages in order: framing, exposure-surface construction, vulnerability-domain mapping, decision-scaling projection overlay, adaptation-robustness evaluation. Do not let projections enter before Stage 4.
- Build the exposure surface independent of how likely each change is. Separate the climate-change hazard from the system vulnerability; the tested range is not limited by the probability of those conditions occurring and should extend beyond the GCM envelope ([@brown-2012](references/bibliography.md#^brown-2012); [@prudhomme-2010](references/bibliography.md#^prudhomme-2010)).
- Read the mapped surface as success and failure domains, and name the failure mode — which objective breaks and why — not just the boundary ([@prudhomme-2010](references/bibliography.md#^prudhomme-2010); [@fowler-2024](references/bibliography.md#^fowler-2024)).
- Add projections only as plausibility weighting, never as risk identification. Stochastic analysis (Stages 2-3) identifies risk; the ensemble (Stage 4) weights it [@brown-2012](references/bibliography.md#^brown-2012).
- Treat ensemble-derived probabilities as subjective weights, not true probabilities — projections are not forecasts, so their skill cannot be calibrated [@brown-2012](references/bibliography.md#^brown-2012). The overlay is optional; skip it when stressors are non-climatic or poorly represented in GCMs.
- Apply effort in proportion to level of concern. Use the DTF phase gates or the CRIDA Level-of-Concern matrix to exit climate-insensitive problems early and reserve deep analysis for sensitive ones ([@ray-brown-2015](references/bibliography.md#^ray-brown-2015); [@mendoza-2018](references/bibliography.md#^mendoza-2018)).
- Evaluate adaptation options by regenerating the surface per option and reading how much of the exposure space each makes acceptable; seek robustness across futures over optimality in one ([@mendoza-2018](references/bibliography.md#^mendoza-2018); [@culley-2016](references/bibliography.md#^culley-2016)).
- Cite a load-bearing method claim through `references/bibliography.md`; resolve every `[@key]` there, not against a repository-local archive.

## Workflow

1. Frame the decision. Set stakeholder-relevant performance metrics and acceptability thresholds; adopt or build the system model. Load `references/stage-playbook.md`.
2. Build the exposure surface. Choose the modeling scope and stressor axes, then perturb via the engine. Apply the tiered-effort gate to size the run.
3. Map performance into vulnerability domains. Read success/failure regions and the failure mode; check whether climate has leverage at all.
4. Overlay projections. Superimpose the ensemble to weight the plausibility of vulnerable domains; treat the result as prioritization, not probability.
5. Evaluate robustness. Regenerate the surface per adaptation option; chain options into pathways with tipping points where required.
6. Verify the run and hand off.

## Verification

- Confirm the threshold-first ordering held: metrics and thresholds were fixed before any perturbation.
- Confirm projections entered only at Stage 4 and were used to weight, not identify, risk.
- Confirm each component capability was invoked through its skill rather than re-implemented.
- Confirm the tiered-effort gate sized the analysis to the level of concern.
- Hand off scoring, benchmarking, and quality review to `skill-maintenance`. Hand off basin-run delivery decisions to the `cst-architect` role.

## Output

- Report the staged result: thresholds and metrics (Stage 1), the response surface (Stage 2), vulnerability domains with failure modes (Stage 3), plausibility-weighted domains (Stage 4), and robustness-evaluated options (Stage 5).
- State which component skills were invoked at which stage, and whether the overlay was applied or skipped.
- State residual risk: the robustness-calibration debate (DTF robustness-forward vs CRIDA tiered-effort-first) is unsettled — surface it rather than resolving it silently.

## References

- `references/stage-playbook.md` — load when executing a stage; per-stage inputs, outputs, and decision points across the five stages.
- `references/orchestration-boundary.md` — load before wiring a component skill into a stage; the plug-in contract and what stays out of scope.
- `references/variants-and-naming.md` — load when reconciling decision scaling, scenario-neutral, DTF, and CRIDA terminology.
- `references/bibliography.md` — load when resolving a `[@citation-key]` to a full APA reference and portable URL.
