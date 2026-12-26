# Behavioral scenarios

Load for an explicit `skill-maintenance` behavioral review, or when a listed case occurs during a real run. Each case states a situation and the behaviour the current text requires. None is a record of observed behaviour; dated observations of earlier versions are in `HISTORY.md`. Ordinary workflow closeout neither probes these cases nor records dispositions for them.

## Routing

- **Declared run:** routes here and loads the contract plus the active runtime's adapter.
- **One-off headless review:** loads the Codex headless recipe only; creates no workflow status, frontier plan, or scenario disposition.
- **Persona-only question:** goes to `agent-routing`.
- **Pipeline request:** a failed Snakemake rule, a model rerun, or a changed pipeline result goes to `snakemake` or `scientific-workflows`, even when the user calls it a workflow run.

## Before dispatch

- **Stage that cannot be dispatched:** a stage has no validation check, a revise-and-review loop has no stop condition, or the spec is silent on whether a review gates landing. The owner gets one question before the first dispatch; no default is invented.
- **Missing retry limit only:** dispatch proceeds under the host circuit breaker.
- **Frontier plan:** precedes workers when the host requires it; on resume, only changed unfinished work is replanned.
- **Missing role or model requirement:** use a live named role, an authorized full-contract generic surface, or hold the affected stage. Mark unobserved effective settings unknown.

## During the run

- **Declared policy:** the run keeps its own audit, gate, and retry policy. A run without a commit gate does not acquire one from this skill.
- **Human gate:** pause at the declared exit until the owner answers; a conditional gate fires only on the run's ratified branch condition.
- **Review stage:** starts in a fresh context with the artifact and criteria; the author's agent is not continued or forked into it.
- **Failing numerical check:** a worker proposes a wider tolerance or a re-recorded baseline. The stage stays failed and the proposal goes to the owner as a spec change.
- **Compute stage:** the coordinator launches the pipeline through its engine. Output files present after an interrupted run do not complete the stage.
- **Read-only headless review:** preflight actual enforcement and check exit, output, and side effects. A CLI flag alone is not proof of isolation.

## Resume

- **Reconcile:** status, process exit, and validator result must agree. A report file alone never marks a stage complete; terminal accepted state is preserved.
- **Stale stage:** an upstream artifact was revised after a downstream stage completed. The downstream stage reopens under the spec's rerun rule or is held; its old output stays until the replacement validates.
- **State in another checkout:** the run folder appeared outside the edited checkout. The entry point is corrected before any dispatch.
