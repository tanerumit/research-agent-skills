# The typed stage graph

Load when declaring, reviewing, or validating a run's `stage_graph`.

This file carries the machine-checkable *encoding* of the CST stage ordering.
The scientific argument for that ordering — why framing precedes execution, why
projections may not select perturbations — belongs to `climate-stress-testing`
and is not restated here. An edit to that ordering forces a matching edit to the
rules below and a `stage_graph_version` bump in the same change.

## Where the graph lives

`scientific_design` is a nested, separately hashable record carrying the
perturbation domain, realization design, indicator and threshold definitions,
acceptance references, the overlay specification, a `bottom_up: true` assertion,
and the typed `stage_graph`. The boolean is retained as a declaration of intent,
but validation does not rest on it: the graph is what is checked, and the boolean
must be corroborated by the graph.

## Nodes and edges

- Each node carries a stable `stage_id` from the capability-slot vocabulary, a
  `stage_interface_version`, the `capability_binding` that executes it, and its
  declared input and output artifact types. The graph itself carries a
  `stage_graph_version`.
- Every input reference carries an `input_role` from a closed vocabulary:
  `system_input`, `stress_test_driver`, `evaluation_reference`,
  `decision_parameter`, or `overlay_input`. One artifact may not carry two roles
  within a single run.
- Each edge is typed by the `input_role` it satisfies, so the graph — not a label
  attached to an artifact — records how each product is consumed. Every input a
  stage consumes must be declared as a typed edge.

## The six ordering rules

Checked as **reachability over the declared graph**, not as adjacency and not as
an observation of execution:

1. `decision_framing` has no incoming edge from any executed stage: indicators,
   thresholds, and the scenario-neutral perturbation domain are fixed before
   execution.
2. `ensemble_generator` accepts only `system_input` and `decision_parameter`
   edges. Every `stress_test_driver` artifact must be reachable from
   `ensemble_generator` and from no other producer.
3. `simulation_engine` and `impact_model` consume only `stress_test_driver`,
   `system_input`, and `decision_parameter` edges.
4. `performance_analysis` precedes `projection_overlay`: the response/exposure
   surface is a declared output of `performance_analysis` and a declared input
   of `projection_overlay`, and `robustness_evaluation` consumes the surface
   rather than the overlay.
5. An `overlay_input` artifact may appear **only** on edges terminating at
   `projection_overlay`. Any other consumer is rejected — including
   `performance_analysis`, so the response surface itself cannot be
   projection-conditioned, and `robustness_evaluation`, which consumes the
   surface rather than the overlay.
6. `projection_overlay` is terminal with respect to the stress test. There is
   **no directed path** from `projection_overlay`, or from any node consuming an
   `overlay_input` artifact, to `decision_framing`, `ensemble_generator`,
   `simulation_engine`, or `impact_model`.

Rules 5 and 6 are the machine-checkable form of the projection-overlay boundary
as declared. Rule 5 confines the artifact to a single legitimate consumer; rule 6
closes the indirect route through any intermediate node. A run whose declared
graph routes a projection product into perturbation selection fails validation,
because the routed artifact must be declared as a typed edge and any path from an
overlay artifact into a driver-producing stage is rejected.

## What the check does and does not establish

Declarative auditability, not execution-time enforcement. Validation checks the
declared graph, never the bytes a component actually read. A run that consumes a
projection product it omitted from its graph, or that types an overlay artifact
as `system_input`, can still present a structurally valid graph carrying
`bottom_up: true`. That is a false declaration — attributable after the fact to
the declaring role, at a specific artifact on a specific edge, which is a
substantial advance over an unfalsifiable global boolean, but it is not an
observation of execution.

The stronger alternative — requiring every adapter to emit an execution-time
consumed-dependency attestation keyed by stage and artifact digest — was weighed
and rejected, because it would raise the adapter floor past what a manual
workspace can meet and so exclude the very adopters this contract must keep
conformant. Treat the residual exposure as a stated known limitation, not as a
defect to close locally.

## Failure diagnostics

Report a graph failure at the offending edge, naming the artifact, its
`input_role`, its producing stage, and the rule number it violates. A structural
report that names only "ordering violation" is not actionable, and the whole
value of the typed graph over the boolean is that the violation has coordinates.
