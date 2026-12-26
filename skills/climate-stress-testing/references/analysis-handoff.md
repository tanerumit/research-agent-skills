# Analysis handoff and acceptance

Use the existing case brief and result metadata for this contract; no additional form or approval gate is required. It complements the run manifest, which owns identity, publication and validation authority. A rerunnable calculation is not by itself qualified decision evidence.

## Commissioning inputs

The commissioning owner supplies the question, intended claim, baseline, indicator definitions, units, temporal conventions, thresholds, options, stressor axes and domain, and requested products. Distinguish the option-by-scenario performance matrix from the robustness scores calculated from it. Name primary and any sensitivity metrics, performance direction, and multi-objective acceptance logic. Use `robustness-metrics` for the selection and scoring procedure.

Supply a model-qualification reference with covered variables, locations, periods or regimes, stressor ranges, exclusions and residual uncertainty. Establish baseline suitability before large ensembles, then assess perturbed responses within their intended domain. A narrower decision claim requires a corresponding qualified use from the validation authority; an owner cannot convert a failed verdict into a pass by relabeling it. Synthetic fixtures can exercise an interface, but must remain labeled as mechanics evidence and cannot support case conclusions.

## Analytical checks

The analyst reports checks appropriate to the requested product:

- Account for expected, completed, failed and excluded option/scenario/realization combinations. Keep failure distinct from acceptable performance and from physical system failure. Do not silently remove failed cells from score denominators or compare options over different scenario support.
- State aggregation across realizations, time and objectives. Preserve realization identities and report variability relevant to threshold crossings rather than concealing it in a mean surface.
- Distinguish sampled values from interpolation or fitted/emulated values. State fitting domain, checks, and extrapolation limits; mark unsupported cells and uncertain failure boundaries.
- Check units, indicator direction, threshold convention, baseline alignment and a representative calculation. Evaluate resolution or threshold sensitivity where it could change the decision.
- Name the authority for a fitted surface or emulator's scientific qualification separately from code correctness. Route qualification to `model-validator` and implementation to an appropriate engineer when those capabilities are needed; do not infer adequacy from a reproducible fit.

When checks expose a material gap, return the affected claim and needed evidence to the commissioning owner. Continue supported analysis where the applicability limits permit it; never silently broaden them.

## Projection product boundary

The CST analyst chooses scenario/horizon or warming-level framing, ensemble selection criteria, and intended interpretation. `geospatial-analyst` prepares and checks projection products under `climate-projections`; `model-validator` supplies deeper qualification when needed. The CST analyst consumes those products and owns alignment with the surface and overlay interpretation.

The handoff records dataset revisions, members and exclusions, scenarios, horizons, baseline and future windows, spatial support, units, calendars, change-factor definitions and processing status. The analyst checks that these definitions match the surface axes and reports points outside the tested domain. Product preparation may run earlier or independently; projection products enter the scientific assessment only as overlay inputs, never as perturbation drivers or robustness weights.

## Return path

Keep checked products, interpretation, applicability limits, missing-cell accounting and reproduction commands with the CST analyst for assessment integration, including when it performs the analysis directly. Return commissioned development-test evidence to the architect for toolbox integration; this does not transfer regular application ownership. The CST analyst commissions case communication. An explicitly commissioned figure handoff may proceed directly without transferring case authority.
