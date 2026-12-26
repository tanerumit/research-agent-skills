# Structure choice

Load when selecting a model structure, time step, or spatial discretization, or when reviewing whether an inherited model suits a new question. Citation keys resolve in `bibliography.md`.

## Start from the decision

Write the purpose statement before looking at candidate models:

- **Variable and location.** Discharge at the outlet, at interior points, storage, soil moisture, or a derived indicator.
- **Time scale.** The aggregation the decision uses (annual yield, monthly availability, daily low flow, sub-daily peak) and the horizon.
- **Flow range.** Which part of the regime the decision is sensitive to.
- **Change to represent.** Which drivers will be perturbed (precipitation, temperature, land use, operations) and through which process each should act.
- **Run budget.** The number of runs the study needs and the wall time available for them.

A structure is adequate when it represents the processes this statement names, at the resolution it names, within the run budget. Familiarity is not adequacy: a survey of published studies found that model choice is predicted better by the modeller's institution than by the study's needs [@addor-melsen-2019](bibliography.md#^addor-melsen-2019). State the reason for a choice even when the model is inherited.

## Map need to minimum structure

| Decision needs | Minimum structure | Typical route |
|---|---|---|
| Monthly or annual water availability at an outlet | Lumped monthly water balance | ABCD |
| Daily flows at an outlet, including low flows or volumes | Lumped or semi-distributed daily conceptual model | GR4J, HBV family |
| Answers at interior points, or spatially varying forcing, land cover, or soils | Distributed model | `wflow` |
| Flood peaks or timing | Sub-daily time step with explicit routing | Distributed or event model |
| Snow or glacier influence on timing | Snow accumulation and melt module | Any of the above with snow |
| Regulated flow: reservoirs, diversions, abstractions | Explicit operations, or naturalized flow as the target | Engine reservoir module or a systems model |

Treat the table as a floor. Step up only for a process the purpose statement names.

## How much complexity the data support

- Rainfall and streamflow records alone identify only a few parameters; added parameters are fitted but not constrained [@jakeman-hornberger-1993](bibliography.md#^jakeman-hornberger-1993).
- Across 429 catchments, structures with more parameters fitted calibration data better but did not perform better on independent data [@perrin-2001](bibliography.md#^perrin-2001). Judge candidate structures on the evaluation period, never on calibration fit.
- No single structure is best across catchments or across diagnostics, and structural differences can exceed parameter uncertainty [@clark-2008](bibliography.md#^clark-2008). When a conclusion could plausibly reverse under another structure, run at least two and report the spread.
- A model can match the hydrograph while misrepresenting how the catchment stores and releases water, which matters once conditions change [@kirchner-2006](bibliography.md#^kirchner-2006). Prefer a structure whose internal states can be checked against something observed.

A distributed model does not escape these limits by being physically based. Its a priori parameter maps carry the information; calibrating many cells against one gauge does not. See `calibration.md` § What to calibrate.

## Time step and space

- Choose the time step from the fastest process the decision depends on, then check that forcing exists at that resolution. Disaggregated daily forcing does not create sub-daily information.
- Treat calibrated parameters as specific to the time step and the forcing product they were fitted with. Recalibrate, or at least re-evaluate, after changing either.
- Choose spatial resolution from the scale of the answer and of the forcing. Finer grids than the forcing resolves add runtime, not information.

## Check the structure against the scenarios

For each perturbed driver, trace the path to the response and confirm the structure contains it:

- A temperature perturbation changes nothing through evaporation when potential evaporation is a prescribed input that was not recomputed.
- A warming scenario in a snow-affected catchment needs a snow module; without one the seasonal shift is absent, not small.
- A land-use or operations scenario needs the parameter or component the change acts on.

A flat or absent response is first a structural question, then a physical one.

## Fit the run budget

Multiply single-run time by the number of runs the design requires. When a distributed model cannot meet the budget, decide explicitly between a coarser grid, a simpler structure for the ensemble with the distributed model as a check at selected points, or a smaller design, and record the tradeoff. Do not shrink the design silently.

## Record

State the purpose, the candidates considered, the structure chosen, the processes it omits that could matter, and the condition under which the choice should be revisited.
