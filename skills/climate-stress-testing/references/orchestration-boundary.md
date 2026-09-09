# Orchestration boundary

Load before wiring a component skill into a stage. This skill is an orchestrator:
its contribution is the stage *sequence* and the binding logic, not the internals
of the capabilities it sequences. This file states the plug-in contract and what
stays out of scope.

## Plug-in points

| Stage | Capability invoked | Component skill | What this skill owns | What the component owns |
|---|---|---|---|---|
| 1-2 | run the system model mapping climate inputs to performance | model-engine skill (e.g. `wflow`) | Which metrics the model must report, and that it runs across every state of the surface | Model configuration, solver, forcing ingestion, run execution |
| 1-2 | establish the system model is trustworthy across the surface | `hydro-model-validation` | When the model must be trusted, and against which framed metrics | Calibration objective functions, validation harness, output evaluation |
| 2 | perturbation engine — stochastic generation, change factors, low-frequency structure | `weathergenr` | The stressor axes, the modeling scope, the range to span | Generator structure, dependence preservation, perturbation mechanics |
| 4 | GCM/RCM ensemble and change-factor extraction | `climate-projections` | When and how the ensemble overlays the surface, and that it weights rather than identifies risk | CMIP/ISIMIP statistics, change-factor computation, ensemble traceability, bias correction |
| 3, 5 | supporting temporal analysis of inputs and performance series | `time-series` | Reading the surface and robustness criteria | General temporal/statistical methods |

## Rules of the boundary

- Sequence the components; do not re-explain their internals. Where the workflow
  calls for a perturbation engine, use `weathergenr`; where it calls for
  the projection ensemble, use `climate-projections`; where it calls to *run* the
  system model, use a model-engine skill (e.g. `wflow`); where it calls to confirm
  that model is *trustworthy*, use `hydro-model-validation`. Running the model
  and validating it are distinct capabilities at distinct slots.
- Keep the stressor-axis and modeling-scope *decisions* in this skill; hand the
  *generation mechanics* to the engine skill.
- Keep the overlay *logic* (plausibility weighting, late entry, optional) in this
  skill; hand the *ensemble construction* to `climate-projections`.
- Treat downstream DMDU machinery (RDM, info-gap, real options) as the territory
  of a dedicated DMDU skill; this skill only invokes it inside the robustness
  stage when simpler design adjustments fail.

## Role boundary

This skill supplies method rules and the stage contract. The `cst-architect`
role owns stress-test design decisions, basin-run sequencing, and delivery — the
role/skill split described in `role-design`. The skill is reusable by any role
running a basin assessment; it does not assume a single calling role.
