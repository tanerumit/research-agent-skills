---
name: project-system
description: >
  Use when creating or adapting a workspace project, choosing where a file
  belongs, scaffolding with Copier, auditing an existing repository for
  agentic-work readiness, cleaning disposable workspace state, or
  saving project progress, maintaining STATUS.md or a task brief and its log, handing work between sessions
  or tools, or deciding whether work needs a durable task handoff or review.
  Invoke when executing or resuming substantial ordinary phased implementation. Not for board
  operations (`todo-board`), Git operations (`git-workflow`), agent routing,
  AGENTS.md prose (`project-instructions`), or package code style.
theme: workflows
version: v0.29.0
---
# Project System

## Scope

Guide project placement, optional scaffolding, migration, admission of durable work, agentic-work readiness, handoff, and outcome checks. The project’s own coherent conventions take precedence over the reference layouts. This skill supplies the task lifecycle around a board when one is installed; `todo-board` owns board state, IDs, queue, and closure. `git-workflow` owns Git isolation and landing.

## Non-Goals

- Use `project-instructions` for `AGENTS.md` prose and `software-documentation` for living reference content.
- Use language discipline skills for code/package internals and `testing-policy` for check selection.
- Use `task-brief` to format an assignment; this skill decides whether a separate durable record is needed.
- Use `agent-routing` for subagent choice, `workflow-driver` for a declared file-backed agent run, and `design-document` for decision-record content.
- Do not require a Brain activation manifest, board, worktree, or review schedule in every project.

## Early route

- **Repository readiness:** load `references/repo-readiness.md` when auditing an existing repository before agentic work or preparing scoped setup repairs. It covers instructions, activation, hooks/permissions, Git, ignore/build boundaries, and verification without imposing optional scaffold features.
- **Placement:** load `references/layout.md` and the applicable section of `references/code-layouts.md` when source or package placement is involved. Cite the row or existing project convention.
- **Creation:** load `references/scaffolding.md` and the needed layout; preview before writing. Choose Brain activation and board view only when requested or useful for this project. Close setup with the readiness check in `scaffolding.md`, which applies `references/repo-readiness.md`.
- **Migration:** load `references/migration.md` and the affected layout. Keep a coherent existing structure unless a change has an actual benefit. A template adoption or update closes with the same readiness check.
- **Task lifecycle:** load `references/workflow.md` only when admitting, saving progress, maintaining project status or a task record and its log, handing off, resuming from a handoff, reviewing, or finishing work. Load `references/phased-execution.md` for substantial dependent implementation.
- **Disposable state:** load `references/disposable-state.md` for inventory, retention, cleanup, or archiving or deleting a project folder; never infer deletion authority from an ignore rule.
- **Taskless job:** identify the board owner before choosing scratch. Board work uses its canonical task folder even when that folder needs a scoped grant. Before the first write of work without a board task, run `scripts/job.py start <purpose>`. It rotates the checkout's `.tmp/job/` and places the work in a session lane or branch when isolation applies. Run `scripts/job.py end` when the job is done. `references/layout.md` § Taskless scratch covers flags, ownership refusals and Git placement.
- **Board operation:** hand off directly to `todo-board`; the project lifecycle reference is unnecessary for a simple board edit.

## Operating Rules

1. **Admit by durable need.** Track work only when a future reader needs progress, rationale, a blocker, or an unresolved decision beyond the current session and Git diff. Several steps, languages, agents, or a worktree alone do not require a board item. Use conversation and Git for routine work; use an existing task record before adding another file.
2. **Place by owner and lifecycle.** Use current guidance, retained records, temporary task material, or scratch according to the project's documented homes. Legacy compatibility preserves existing material only: new files use current homes even in existing repositories, as defined in `references/layout.md`. Create optional folders only when used. Keep the machine-consumed `dev/` grammar in `references/layout.md` authoritative for projects that adopt it; validate their declared exceptions. Otherwise retain coherent existing conventions.
3. **Handoff only what must survive.** Record objective, settled decisions, current state, exact checks/results, blockers, and one next action in an existing task record or a short sidecar when needed. A prior transcript is not a dependency. At closure, promote rules and rationale a future reader needs to their maintained home. An adopted board retains the task folder under `dev/tasks/_completed/`; let `todo-board` perform its own closure checks.
4. **Honor existing authorization.** For a migration, make the proposed paths and collision risks reviewable. An authorized additive change can proceed without a new approval just because it creates a file or commit. Hold destructive changes or overwrites outside existing authorization, scope expansions, and unresolved external references for an owner decision. Follow `git-workflow` for branches, commits, worktrees, and integration.
5. **Validate the actual outcome.** Use `testing-policy` and the project's documented checks. Report exact commands and results. A project review runs when the user, project rule, or accepted plan explicitly calls for one; no agent-declared milestone or calendar cadence is implied. A review finding alone does not authorize its repair. Retain a review only for an identified reader or evidence requirement.
6. **Keep disposable work bounded.** Check absolute containment, links, unreadable paths, active writers, and retained evidence before cleanup. Tools that create a root per run bound their own retention; clean task scratch when a reused session worktree is landed or parked. An ignored path or generated label is not permission to delete it.

## Workflow

Classify the request with the early route, inspect the existing project contract, then act within its authorization. Before implementing consequential public parameter, configuration, or file-layout changes, apply the user-facing decision step in `references/phased-execution.md`, even when the implementation itself fits in one phase.

## Verification

- Check placement against the project's convention or `layout.md`, and verify scaffold output or migration collisions before writing.
- After creation or template adoption, report the readiness verdict for the intended workload and runtimes.
- Check whether any handoff or review file has a future reader; ensure exact validation and required evidence survive task closure.

## Output

State the chosen path or lifecycle decision, work completed, exact checks, remaining owner choices, and any durable handoff or evidence location.

## References

- Checking an existing repository before agentic work: `references/repo-readiness.md`
- Placing, creating or migrating files, or using the machine-consumed `dev/` grammar: `references/layout.md`
- Placing source, tests or packages for scripts, R, Python, or a combined package: the applicable section of `references/code-layouts.md`
- Creating or updating a project with Copier: `references/scaffolding.md`
- Migrating an existing project: `references/migration.md`
- Admitting durable work, handing it off, maintaining or resuming project status, reviewing, or closing an outcome: `references/workflow.md`
- Running or resuming substantial dependent implementation: `references/phased-execution.md`
- Listing or cleaning scratch, or archiving or deleting a project folder: `references/disposable-state.md`
- Starting, checking or ending work without a board task: `scripts/job.py` (`start`, `status`, `end`); tests in `scripts/tests/test_job.py`
- Recording a readiness run in writing: `assets/readiness-checklist.md` (`references/repo-readiness.md` § Live checklist)
- Retaining a handoff or review, only when one is justified: `assets/handoff.md` and `assets/review.md`
- Adopting the ignored lane-local status convention in `references/workflow.md`: `assets/status.md`
