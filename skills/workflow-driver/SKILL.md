---
name: workflow-driver
description: >
  Use when driving a multi-stage, multi-agent workflow run with durable
  file-backed state on Claude Code or Codex, or resuming one from file-backed
  status. Trigger when dispatching a run stage-by-stage at its gates, mapping
  run stages onto a runtime's spawn primitives, reconciling a resume point,
  porting a Claude driver to Codex subagents, or running an ad-hoc headless
  `codex exec` dispatch for a GPT second opinion or external review. Not the
  run's own stage logic or gate copy, persona routing for one task
  (`agent-routing`), or a repository-specific workflow profile.
theme: agent-system
version: v0.15.0
---
# Workflow driver

## Scope

The runtime-neutral driver for **any multi-stage, multi-agent workflow run with
durable file-backed state**, plus one-off **headless dispatch**. It reads the
run's spec and drives it at the gates under whichever runtime is active. It is
**runtime-neutral**: the orchestration semantics live in a neutral capability
contract, and Claude Code and Codex are co-equal adapters that project it. The
skill adds only that contract, the per-runtime mechanics, and the dispatch
discipline — never the stage logic, dispatch prompts, or gate copy, which are
canonical in the run's own spec.

**Neither runtime is the canonical source.** Do not describe the workflow in one
runtime's vocabulary and translate to the other. Read the neutral contract
(`references/runtime-contract.md`), then read the active runtime's adapter.

Repository-specific commands, paths, gates, and recovery actions are optional
profiles, never prerequisites for this driver. Detect the target repository
before loading one. For the brain checkout, load
`references/brain-profile.md`; elsewhere, use only the run's own spec and the
portable runtime adapter.

## Non-Goals

- The stage logic, dispatch prompts, and gate copy — canonical in the run's own
  spec/driver.
- The machine spec (stages, owners, artifacts, branch decisions, model tiers) —
  the per-run `workflow.yml` (or equivalent) wins; this skill never forks it.
- Repository-specific bindings — load a profile only when its detection
  conditions hold.
- Persona routing for a single task — `agent-routing`.
- Skill/role *craft* — `skill-design` / `skill-maintenance`, `role-design` /
  `role-maintenance`.

## Workflow

1. **Read the run's spec/driver** for *what* each stage does. Load a
   repository-specific profile only after detecting that repository.
2. **Pick the runtime** → read its adapter reference for *how* to dispatch:
   - Claude Code → `references/claude-adapter.md`
   - Codex (in-process subagents or headless `codex exec`) → `references/codex-adapter.md`
3. **Recover the resume point** from the run's file-backed `status` (which stages
   are `[done]`), never from conversational memory.
4. **Drive stage-by-stage**, honoring the neutral contract's gates, continuation,
   validation, and the **fail-closed permission rule** (below). Pause at every
   human gate until the user answers.
5. **Reconcile** at Ship: re-run `validate`; the file-backed state is authoritative.

## Core invariants (both runtimes)

- **Resume is file-backed.** `status` is the resume source; `list` finds open
  runs; `validate` checks artifacts (and that every declared handoff target
  resolves, where the spec declares them).
- **Run state must land in the checkout this session is editing.** After `start`,
  confirm the run folder was actually created there. A run CLI installed on
  `PATH` may resolve its own root from its script's location rather than the
  working directory, so a run started inside a git worktree can scaffold into a
  *different* checkout of the same repository and still report success — naming
  the wrong path in its own success message. Verify rather than trust the
  message; if it resolved elsewhere, relocate the folder and switch to an entry
  point that resolves from the working tree (typically the in-tree script) before
  dispatching any stage. Left unchecked this splits the run: state accumulates in
  one checkout while the artifacts are edited in another, and the commit gate
  stages a folder the session never wrote.
- **Nothing is staged or committed before the commit gate.**
- **One writer per artifact.** Favor parallel *read-heavy* stages (research find
  lanes, audits, independent checks); assign explicit file ownership where
  parallel writers are unavoidable. A stage that serves as a **quality gate**
  (e.g. an audit battery) is never trimmed to save tokens.
- **Chunk the fetch stage** per source or lane so one failed fetch re-runs only
  its chunk, never the whole batch.
- **Permissions fail closed.** When a stage declares a required isolation
  (read-only) that the runtime cannot *enforce*, pause for explicit approval
  rather than proceeding — a brief's authority boundary is a statement of intent,
  not an enforcement mechanism. Codex mechanics and the Windows caveat:
  `references/codex-adapter.md`.

## Run CLI (whatever the run exposes)

A file-backed run exposes start / status / list / validate operations; recover
the resume point from `status` and reconcile with `validate` at Ship. The exact
surface belongs to the run's spec or optional repository profile, not this
skill.

## Verification

- Confirm the resume point against `status` before dispatching; re-run `validate`
  at reconcile — the file-backed state is authoritative.
- Confirm each spawned agent identity resolves in the active runtime (Claude:
  `subagent_type`; Codex: a named agent profile). If an identity is missing,
  use the active repository profile's activation command when one exists;
  otherwise stop and report the missing runtime configuration rather than
  inventing a brain command.
- Report any stage whose intended tier could not be honored (advisory fallback on
  Codex), skipped or conditional gates, continuation fallbacks, and residual risk.
- At the end of a Codex workflow run, compare what naturally occurred with the
  partial/pending rows in `references/behavioral-scenarios.md`. Promote a row
  only when the exact behavior occurred and a durable run record captures it;
  do not schedule extra agents or synthetic runs merely to complete the matrix.
- For headless dispatch under a read-only intent: confirm the sandbox preflight
  passed (or the owner approved running unsandboxed), then verify after the run —
  `git status --short` plus mtime-vs-run-window attribution.

## Output

State the workflow and lane, runtime, run slug, resume point, stages dispatched,
gate outcomes, continuation/tier fallbacks, and permission-preflight result.

## References

- `references/runtime-contract.md` — the runtime-neutral workflow contract and
  the ten-capability model + capability matrix. Read first, every run.
- `references/claude-adapter.md` — Claude Code projection (`Agent` /
  `SendMessage` / `AskUserQuestion`; enforced model + permissions).
- `references/codex-adapter.md` — Codex projection: in-process subagents vs.
  headless `codex exec`, advisory model tier, fail-closed permission preflight,
  and the ad-hoc headless-dispatch recipe.
- `references/behavioral-scenarios.md` — trigger / near-miss / continuation /
  gate / tier / resume / validation / sandbox scenarios with dated evidence
  states; use it to select the next unobserved live variant rather than
  repeating already-proven mechanics.
- `references/brain-profile.md` — optional brain checkout detection and the
  handoff to its canonical workflow binding; do not load elsewhere.
- `references/gpt-review-howto.md` — worked how-to for the ad-hoc `codex exec
  review` second-opinion dispatch (commands, quirks, subscription-only auth);
  the concrete companion to the codex-adapter's headless-dispatch recipe.
