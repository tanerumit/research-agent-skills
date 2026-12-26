# Runtime-neutral workflow contract

Load for a declared multi-stage run, including resume. The run's spec is authoritative for stages, predicates, roles, artifacts, validation, retry budgets, continuation, human gates, and commit timing. This reference maps those requirements to live runtime capabilities; it adds no audit cycle, schema bounce count, or gate. `SKILL.md` Operating Rules govern every stage and are not repeated here.

## Stage and state contract

- Dispatch a stage only when its declared condition is true and its named inputs exist. A schema, scientific, or audit gate remains as strong as the run specifies.
- Treat human gates as pauses at declared stage exits. A conditional gate fires only when the run's ratified branch condition fires. Obtain the user's decision before dependent work.
- Recover from the run's durable status and on-disk artifacts, not chat memory. A completion mark, a file on disk, or a wake notification counts only when it agrees with the actual process exit and validation result. Preserve partial outputs.
- Continue a suitable agent when the run and runtime allow it, within Operating Rule 2; otherwise re-prime an authorized replacement from the stage brief and durable state. Count retries and follow the run's limits plus the host circuit breaker.
- One worker owns each writable artifact. Parallelize read-only or disjoint write work; sequence dependencies and shared writes. Scratch trees, caches, and environments that two stages write count as shared.
- **Resolve roles live.** Use the live named role. A missing role follows `agent-routing`'s full-contract generic rule only when host and run authority permit it; otherwise hold the stage and report the gap.

## Stage record and staleness

When a stage's checks pass, write to the run's existing status record: the identity of each input it consumed and of the brief it ran from (commit, hash, or version), requested and effective settings, the output's identity, and the validation result. Use the fields the run already has; add no status artifact.

A completion holds only for the inputs it recorded. When an upstream output's identity changes, through a revision after a gate, a repair, or a rerun, every completed stage that consumed the old identity is stale, and so is each stage downstream of it. Apply the spec's rerun rule to a stale stage; where the spec has none, hold it for the owner. Keep the stale output until its replacement validates.

A failed numerical or scientific check is a finding to investigate. Passing it by widening a tolerance, re-recording a baseline, or swapping the metric falls under Operating Rule 2; `scientific-workflows` owns how an accepted baseline change is made and recorded.

## Compute stages

A stage whose work is a pipeline run, model run, or build belongs to its engine. The coordinator launches it through the engine and the host's process tooling and watches it there; workers do the bounded judgement before and after the run. Delegate the run itself only when a worker's judgement is needed while it executes.

Take completion from the engine's terminal result and its own completeness check, because an interrupted engine leaves plausible partial files. Record the invocation as the stage's output identity: command, configuration, environment or lock identity, and input manifest where the pipeline has one. Rerun through the engine, which decides what is out of date; never mark, touch, or delete outputs by hand to make a stage look current.

## Live capability mapping

Resolve the active runtime's capabilities once per run/session or one-off dispatch: spawn and roles, context (history or fresh, continuation), model and effort, isolation, structured output (a supported schema surface, or a file checked with the run's declared validator), and waiting and stopping. Reuse that observation while runtime version, configuration, identity, and required boundary are unchanged. Recheck on change, uncertain resume, or failed enforcement. Before each stage, match its requirements to those capabilities under the Operating Rules.

Read capabilities from the runtime's live tool surface and configured policy. Treat an adapter's example as a recipe to verify, and a generated profile as no proof of capability. A runtime without its own adapter (currently Copilot CLI) is driven from this contract alone, with capabilities read from its live CLI. Report any required capability the runtime cannot meet, and preserve stage quality checks, explicit pins, and scientific requirements.

## Planning and recovery

Apply `agent-routing`'s frontier allocation when required for a declared multi-stage run. Bind open choices against the live catalog and store the plan in existing run state. On resume, revalidate remaining work and capabilities; replan only affected unfinished stages. Planning adds no worker authority or human gate.

For a stalled or interrupted stage, add to its record the agent or process attempt identity and the terminal exit or timeout. For a one-off dispatch, report these in the response or an already-authorized task record; create no new status artifact. Reconcile them before deciding whether to continue, repair, retry, or ask the owner; a retry uses the run's idempotency procedure where it has one.
