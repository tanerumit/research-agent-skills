---
name: workflow-driver
description: >
  Use when driving a declared multi-stage agent workflow, resuming a run
  from durable file-backed state, or mapping stages onto Claude Code, Codex,
  or Copilot. Invoke when dispatching a one-off headless `codex exec` review.
  Not for ordinary phased implementation (`project-system`), writing a run's
  spec, stages or gates (`design-document`), computational pipelines such as
  Snakemake or model runs (`snakemake`, `scientific-workflows`), or persona
  selection (`agent-routing`).
theme: workflows
version: v0.21.0
---
# Workflow driver

## Scope

Execute a declared agent workflow's stages and gates through the active runtime, resume it from durable state, or make one headless review dispatch. The run spec owns stages, prompts, roles, budgets, validation, continuation, human gates, commit authority, and acceptance. This skill maps those requirements to supported runtime actions and adds no audit cycle or approval gate of its own. `agent-routing` selects eligible personas and allocations without changing the run's fixed requirements.

## Non-Goals

- Use `project-system` for ordinary phased project work without a declared multi-agent run and durable workflow state. Research or authoring needs no declared run merely because it has several steps.
- Use `design-document` to write or revise a run spec: its stage logic, gate copy, quality checks, and recovery limits.
- Use `snakemake` and `scientific-workflows` for a computational pipeline; a stage here only invokes one through its engine.
- Use `agent-routing` for a one-task persona decision.

## Route

Honor the host's workflow entry-plan approval before execution. Reuse an approved plan and existing decisions; runtime setup does not introduce another approval gate.

- **One headless dispatch:** load only `references/codex-adapter.md` and follow its headless recipe under the Operating Rules. No run state, frontier plan, or scenario matrix is needed unless the task separately requires one.
- **Declared run or resume:** follow the Procedure.

## Operating Rules

These govern both routes. The references add mechanisms and cite these rules by number.

1. **Follow declared ownership and gates.** Dispatch a stage only when its dependencies and inputs are ready. Pause at a declared human gate until the owner answers. Enforce one writer per artifact; parallelize only compatible ownership. Stage agents produce deliverables; the coordinator plans, integrates, and verifies rather than replacing a required worker.
2. **Keep the judge separate from the maker.** A stage's worker never edits that stage's validator, thresholds, or reference baseline; changing one is a spec change for the owner. A worker's completion report is a claim: the declared check runs outside that worker before the stage is marked complete. A declared review or audit stage gets a fresh context holding the artifact and its criteria, never a continuation of the agent that produced the artifact.
3. **Report effective settings.** Record requested and observed effective model, effort, and other settings separately; mark unobservable values unknown. Hold a stage whose required setting cannot be established. Preserve explicit pins and scientific requirements.
4. **Prove isolation.** A prompt or an advertised flag is not isolation. Prove the runtime enforces the required boundary, or hold for the owner's explicit decision; never silently run with weaker permissions.
5. **Replace only terminal work.** Confirm an earlier agent or process is terminal before replacing it, and check what a prior attempt already changed before retrying a side-effecting step. Reconcile status with exit, artifact identity, and validation; file existence alone does not prove completion.
6. **Keep run state in the edited checkout.** After start, verify the run folder is under the checkout being edited. An installed CLI may resolve paths from its own location. Correct the entry point before dispatch if state appeared in another checkout. Follow the run's declared commit policy if any; otherwise follow host Git and authorization rules without inventing a gate.

## Procedure

For a declared run or resume, load `references/runtime-contract.md` and the active runtime's adapter if it has one; Copilot CLI uses the contract alone.

1. **Read the spec and status.** On resume, select the run's recorded contract and status first, and read only what the remaining stages need. A completed review run stays terminal while its containing implementation task continues.
2. **Check that the remaining stages can be dispatched.** Each needs its inputs, its output artifact and writer, and the check that validates it. Every revise-and-review loop needs a stop condition. The spec must say whether a declared review has to pass before its subject is committed or landed. Put the gaps to the owner in one question before the first dispatch, and send spec repairs to `design-document`. A missing retry limit alone is no gap: the host circuit breaker applies.
3. **Reconcile.** Compare stage marks with the actual artifacts, with process and agent state, and with the input identities each completed stage recorded. A completed stage whose inputs have since changed is stale; the contract's staleness section says what follows.
4. **Plan and bind.** Apply `agent-routing`'s frontier contract before workers when the host requires it, using a saved valid plan on resume. Match each stage's requirements to live runtime capabilities.
5. **Dispatch, validate, record.** Dispatch ready stages under the spec's gates. On return, run the declared checks, then write the stage record to existing run state before marking the stage complete.
6. **Complete.** Apply the spec's final validation and completion checks. `project-system` or `todo-board` owns the containing task's closeout; run completion closes the workflow run only.

## Verification

- Before reporting, read the run's status record back: every stage is complete with a validation result and recorded inputs, or is held or stale with its reason.
- For headless work, check the process exit, deliverable validity, and actual side effects using the adapter's recipe.
- Use `references/behavioral-scenarios.md` only for an explicit `skill-maintenance` review or when a listed case occurs in a real run; ordinary closure has no matrix or probe-disposition obligation.

## Output

For a run, state its resume point, dispatched stages, gate decisions, validated outputs, effective settings, stale or held stages, fallback or conflict, and next action. For one headless dispatch, state exit, validated result, isolation finding, and side effects. Report success or failure against the task's acceptance checks and any remaining risk.

## References

- How do stage state, staleness, compute stages, capability mapping, and recovery work for a declared run? `references/runtime-contract.md`
- What is specific to Claude Code workers, long-running stages, and isolation? `references/claude-adapter.md`
- How is a Codex stage or a one-off headless `codex exec` review dispatched and checked? `references/codex-adapter.md`
- Which cases should a maintenance review test this skill against? `references/behavioral-scenarios.md`
