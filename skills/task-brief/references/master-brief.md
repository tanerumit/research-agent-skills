# Multi-phase brief

Load when phases need independent handoff, separate context windows, or a durable program view. Reuse an existing authoritative task or workflow record; create a master file only when a future reader needs one.

## Program contract

State the common outcome, the settled constraints, each phase's deliverable, the dependency edges, and the checks that only make sense after integration. Keep phase-local instructions in each phase's brief. A compact table often suffices:

| Phase | Deliverable | Depends on | Acceptance |
|---|---|---|---|
| P1 | Concrete result | Prior result or decision | Observable check |

Derive the phases from the dependency graph. Sequential phases may revisit the same file; concurrent writers need disjoint file ownership and an integration owner. List a material unknown as inspection work inside a phase, done inline unless `agent-routing` passes a separate worker for it. Before handoff, check the planned deliverables and the inspected consumers for work that no phase owns.

The phase table is navigation. Progress lives in the existing record: `project-system` owns ordinary phase and task resumption, and `workflow-driver` owns a declared file-backed run. On resume, reconcile that record with Git and the artifacts through its owner. A saved phase brief names its own outcome and acceptance without copying the program's common rules.

## Worker packet

When an authorized specialist needs a bounded handoff, apply `agent-routing` and pass the objective, scope, targets, relevant decisions, authority and side-effect boundary, deliverable, checks, and an instruction not to delegate further. Give each concurrent writer explicit file ownership. Include the source excerpts or exact paths the worker needs, and ask for concise evidence and blockers. A worker packet becomes a separate tracked brief only when its state must survive a session or an independent handoff.
