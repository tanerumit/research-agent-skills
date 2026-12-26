# Frontier planning for multi-agent work

## Trigger and authority

Before the first worker in a declared multi-stage agent workflow, or in a substantive authorized multi-agent task, bind tasks, roles, allocations, dependencies, ownership, checks, and integration. Preserve the host's fixed stages, specialist requirements, model pins, human gates, and continuation rules. An ordinary single-worker task needs no frontier plan unless the host requires one. A plan adds neither delegation authority nor an approval gate.

The coordinator plans inline when it has sufficient frontier capability. If the host authorizes an additional planning agent, dispatch one bounded planning-only task to a suitable live registered role. A generic planner is available only when the host explicitly authorizes that agent and the runtime supports the required planning contract; label it `anon:`. Count the planner as one distinct agent when checking a single-worker limit. If the host requires frontier planning but forbids an additional agent and the coordinator cannot meet that requirement, hold dependent workers and report the conflict. Do not reinterpret a required plan as permission to create a second agent.

Choose the planner from live model/effort capabilities, normally high effort for unresolved scientific, methodological, or architectural choices. Do not infer a provider's capability from its name alone. If the preferred choice is unavailable, use a suitable alternative that preserves specialist instructions, workflow pins, and checks, and record the constraint. Continue independent authorized work when a dependent task is held.

## Plan contract

Supply the objective, authorized scope, constraints, relevant evidence, live role catalog, available model/effort combinations, pins, concurrency and write limits, and existing workflow specification. Include budget or latency constraints only when known.

Return a short ordered plan with one entry per independently verifiable task: deliverable and boundary; live role identifier; supported model/effort and fallback with capability rationale; predecessors and write ownership; acceptance checks and escalation condition. Bound maximum concurrent workers and each worker's packet or file scope. Reopen a packet only after a failed acceptance check or changed contract; routine follow-on scope gets a new allocation decision. Identify the integration owner. Show the compact plan before worker dispatch, with a workflow sketch of the agents: one node per worker in stage order, each giving its stage, role, scope and read-only or write boundary, model and effort, what is handed in and what is handed out, and arrows for dependencies and parallel branches. A table plus a short text flow suffices for up to about four workers. For a larger or branching plan, or when the owner asks, render the sketch as a local HTML page through the host's preview route and link it; the page is scratch, not a second planning record. A worker edits only assigned targets; overlapping ownership goes to the integration owner. One suitable worker may handle compatible stages when each stage keeps its own checks.

For an ad hoc task, a conversation plan can suffice. For a durable workflow, store the plan in the existing run record through `workflow-driver`; avoid a second planning file. On resume, revalidate remaining scope, evidence, role availability, pins, and dependencies. Replan only affected unfinished tasks when one changes. A successful step alone does not require another planner.

## Run log

In an authorized multi-agent run, the coordinator prints these lines in its own messages, each alone on a line, so the run can be reviewed afterwards. They cost one line per event; skip them for a single-worker dispatch.

```text
runlog: plan | <run> | workers=<n> | writing=<w> | task=<board id or ->
runlog: worker | <run> | <label> | role=<role> | class=<work class> | provider=<claude|codex> | model=<model> | effort=<effort> | scope=<read-only|write>
runlog: result | <run> | <label> | outcome=<accepted|reworked|failed|inline> | model=<observed or unknown> | effort=<observed or unknown> | retries=<n> | defect=<none|missing-input|scope|access|tool|other>
runlog: end | <run> | interventions=<n>
```

- `<run>` is a short identifier unique to the run, such as `2026-12-14-tiers`; `<label>` names one worker within it. Neither contains `|` or `=`.
- Print `plan` and one `worker` line per planned worker with the plan. Print a worker's line again when the owner or a replan changes its allocation.
- Print `result` when a worker's return is reconciled: `reworked` when it needed a follow-up, `inline` when the coordinator finished the task itself. Give the model and effort actually observed, or `unknown`; do not repeat the request.
- Print `end` when the run finishes or is abandoned, counting the times the owner had to step in beyond approving the plan.

Where the host provides a run report, it reads these lines from session records; they replace no workflow record or receipt.

## Allocation and escalation

Use the following as starting categories, not measured model rankings:

| Work | Work class |
|---|---|
| Unresolved scientific, design, or methodological judgment | `judgment` |
| Well-specified implementation, debugging, substantive tests, research, authoring | `execution` |
| Mechanical transformation, routine extraction, formatting | `mechanical` |
| Rapid or trivial read-only work | `lookup` |
| Final integration | Match remaining uncertainty and consequence |

A work class names a capability tier and effort, not a model. Where the host provides a resolver, use it for the worker's provider, which may differ from the coordinator's; otherwise choose the nearest supported option and say so.

Choose by the task, not the role title. A scientific algorithm with unresolved methodology retains frontier judgment even when an engineer implements it. Split settled method from execution only when the packet preserves assumptions and acceptance checks. Weigh planning, handoff, rework, and verification overhead when choosing agent count. Parallelize only independent tasks with compatible ownership and capacity.

Workers report unexpected complexity, failed acceptance, or unresolved assumptions. Diagnose the cause before changing allocation: missing data or a broken tool is not cured by stronger reasoning. Return unresolved scientific or conceptual choices to appropriate frontier judgment. Follow the host's retry and continuation limits.

## Evidence

Where a run has an existing record, store the plan there and record requested versus effective role, model and effort, marking unknowns. Create no ledger for ad hoc or read-only work; report in the conversation instead. Make no savings claim without a measured baseline.
