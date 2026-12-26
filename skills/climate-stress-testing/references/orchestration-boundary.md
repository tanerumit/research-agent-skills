# Orchestration boundary

Load before wiring a component skill into a stage. This skill is an orchestrator: its contribution is the stage *sequence* and the binding logic, not the internals of the capabilities it sequences. This file states the plug-in contract and what stays out of scope.

## Plug-in points

| Stage | Capability invoked | Component skill | What this skill owns | What the component owns |
|---|---|---|---|---|
| 1-2 | run the system model mapping climate inputs to performance | model-engine skill (e.g. `wflow`) | Which metrics the model must report, and that it runs across every state of the surface | Model configuration, solver, forcing ingestion, run execution |
| 1-2 | establish the system model is trustworthy across the surface | `hydrologic-modeling` | When the model must be trusted, and against which framed metrics | Calibration objective functions, validation harness, output evaluation |
| 2 | Weather generation and perturbation | `weather-generation` | The stressor axes, modeling scope and range | Generator choice, dependence, achieved changes and baseline validation |
| 4 | GCM/RCM ensemble and change-factor extraction | `climate-projections` | When and how the ensemble overlays the surface, and that it weights rather than identifies risk | CMIP/ISIMIP statistics, change-factor computation, ensemble traceability, bias correction |
| 3, 5 | supporting temporal analysis of inputs and performance series | `time-series` | Reading the surface and robustness criteria | General temporal/statistical methods |
| 5 | choose and compute the option×scenario robustness metric | `robustness-metrics` | That each option's surface is regenerated and scored against the fixed acceptance criteria, without projection weights | Metric selection, scoring procedure, multi-objective acceptance logic |

## Rules of the boundary

- Sequence the components; do not re-explain their internals. Where the workflow calls for synthetic weather, use `weather-generation`; where it calls for the projection ensemble, use `climate-projections`; where it calls to *run* the system model, use a model-engine skill (e.g. `wflow`); where it calls to confirm that model is *trustworthy*, use `hydrologic-modeling`. Running the model and validating it are distinct capabilities at distinct slots.
- Keep the criteria for stressor-axis, perturbation-range, and modeling-scope choices in this skill; `cst-analyst` fixes their values for a geographic case, and the engine skill owns generation mechanics.
- Keep the overlay *logic* (plausibility weighting, late entry, optional) in this skill; hand the *ensemble construction* to `climate-projections`.
- Treat downstream DMDU machinery (RDM, info-gap, real options) as uncovered: no owned skill supplies it. When the robustness stage needs it, report the gap as `SKILL.md` Non-Goals directs.

## Role boundary

This skill supplies method rules and the stage contract. `cst-analyst` owns regular application framing, sequencing, analysis and delivery. `cst-architect` owns toolbox development, including functionality, use-case support, tooling and development test cases; it has no supervisory role in regular applications. A bounded development request does not transfer case decisions or run ownership. The skill supports application and development work (see `role-design`).
