---
name: project-system
description: Use when setting up or operating a workspace project's structure and day-to-day workflow. Trigger when creating a project, scaffolding with Copier, deciding where a file belongs, choosing generic/R/Python/hybrid layout, migrating an existing project, or running the task lifecycle — admitting, handing off, reviewing, or closing tracked project work. Not for authoring AGENTS.md / CLAUDE.md prose (project-instructions) or code style and package internals (language discipline skills).
theme: tooling-cli
version: v0.12.0
---

# Project System

## Scope

One entry point for setting up and operating a `workspace/<project>/`
repository: generic and language-specific layout, project creation via the
bundled Copier template, migration of an existing project, and the lean
Markdown task/handoff/review/closure lifecycle. Detailed guidance lives in
lazy references; this file is the router and the invariants.

## Non-Goals

- Author `AGENTS.md` / `CLAUDE.md` prose and policy — hand off to
  `project-instructions`; this skill only places the files and states the lean
  task gate they should carry.
- Set code style, tests, imports, or package internals — use the language
  discipline skills after a file's location is settled.
- Own the task board itself — `todo-board` owns the note-per-item model, ID
  scheme, states, queue, `LOG.md` closure, and the `todoboard` CLI. This skill
  scaffolds the board into `dev/` and wraps it with handoff, review, and lesson
  promotion.
- Own reproducibility, data-governance, model-validation, or Git ceremony —
  those stay with their project-specific skills and `git-workflow`.
- Author decision records as documents — `design-document` owns that format;
  this skill only routes a decision *to* `dev/decisions/`.

## Core invariants

- **Admission gate before ceremony.** Small, immediately completable work
  that the diff and Git history fully explain creates no task ID, board item,
  or draft note. Track work only when it needs visibility beyond the current
  session (see `references/workflow.md`).
- **One note, one ledger row.** An admitted task has exactly one `dev/tasks/`
  note while live and, at closure, one `dev/LOG.md` row and no leftover draft.
  The board mechanic is `todo-board`'s; this skill neither reimplements it nor
  writes a second closure record into `dev/tasks/`.
- **Every document declares one lifecycle policy.** Assign
  `maintained-current` to current reference and reusable workflow documents,
  `append-only` to ledgers and revision logs, `frozen-with-supersession` to
  milestone and review snapshots, and `temporary` to task-backing drafts. Place
  a document by the question it answers and the policy it needs, not by calling
  everything important "durable." `project-reference-docs` governs living
  reference content; artifact-specific skills may select a stricter policy.
- **Cited notes are records, not drafts.** A working note that anything
  durable cites — a test, a module, a config, a tracked document — is
  promoted at closure, never deleted, and its citations are updated in the
  same commit. Ephemeral-by-contract folders (`drafts/`, `.tmp/`) must never
  hold the only copy of a primary source.
- **Self-contained handoffs.** A handoff note lets the next session, runtime,
  or agent continue without the prior transcript; reconstruct state from Git
  and artifacts when a handoff is incomplete rather than guessing.
- **Exact validation.** Record the commands or checks run and their
  outcomes, not "validated" or "looks correct."
- **Non-destructive setup.** Scaffolding and migration never overwrite or
  move existing files as a side effect. Preview first (`copier --pretend`,
  `_skip_if_exists`, a written move plan) and require approval before writing
  over tracked work.
- **Canonical instructions.** `AGENTS.md` is the shared source; `CLAUDE.md`
  imports it. Claude and Codex must receive the same core guidance.
- **Tracked activation source.** Track project capability selection in
  `.claude/agent-manifest.yml`; generated provider directories are adapters and
  stay gitignored. The manifest is the one tracked file inside `.claude/`, so
  ignore that directory's generated contents rather than the directory itself.
- **Honest command surface.** Activating `todo-board` makes the skill
  available; it does not install a bare `todoboard` executable. Scaffolded
  docs route operations through the skill unless a host wrapper is installed
  and documented.
- **Isolated parallel writers.** Concurrent writing agents each get their own
  branch and worktree; the orchestrator lands verified changes sequentially.

## Intent router

Load only the reference(s) for the current request.

| Request | Load |
|---|---|
| Admit, hand off, review, or close work; apply the task gate | `references/workflow.md` plus the needed `assets/` template |
| Add, advance, order, or close a board item; board states, IDs, queue, `LOG.md` | Hand off to `todo-board` |
| Decide where a file belongs | `references/layout.md`, plus one language variant when relevant |
| Classify a document lifecycle or decide whether it is current reference, record, or temporary | `references/layout.md`; hand current-reference craft to `project-reference-docs` |
| Create a new project | `references/layout.md`, `references/scaffolding.md`, and `template/` |
| Adapt / migrate an existing project | `references/migration.md` plus the relevant layout references |
| Choose or review R / Python / hybrid structure | `references/layout-r.md`, `references/layout-python.md`, or `references/layout-hybrid.md` (each assumes `layout.md`) |
| Author or audit `AGENTS.md` / `CLAUDE.md` | Hand off to `project-instructions` |

A lifecycle request (admit/handoff/review/close) loads `workflow.md` only — it
must not pull in layout variants or Copier mechanics.

## Workflow

1. Classify the request against the intent router; load the matching
   reference(s) and nothing else.
2. For lifecycle work, apply the admission gate in `references/workflow.md`
   before assigning any task ID.
3. For placement, name the target path and the layout row that justifies it;
   report drift separately from the immediate task.
4. For creation, select the `project_type`, render with the bundled
   `template/`, then run `references/scaffolding.md`'s dry-run,
   provider-neutral activation, and post-scaffold steps.
5. For migration, audit the existing conventions, produce a reviewable move
   plan (`references/migration.md`), and stop before moving tracked files.
6. Hand agent-instruction authoring to `project-instructions`, living project
   reference craft to `project-reference-docs`, and code changes to the
   language discipline skills.
7. Record exact validation and route each durable lesson to one destination
   (see the promotion table in `references/workflow.md`).

## Verification

- The loaded reference set matches the request type; a lifecycle request did
  not load layout or Copier material.
- Placement decisions cite a layout row; scaffolding used pretend mode or
  `_skip_if_exists`; migration produced a plan, not silent moves.
- Instruction-file authoring was handed to `project-instructions`.
- Current project-reference authoring was handed to `project-reference-docs`.
- Hand off to `skill-maintenance` for scoring, benchmarking, or trigger
  review after non-trivial redesign; hand manifest / activation wiring to
  `brain-agent-system`.

## Output

- **Placement** — the recommended path, its layout layer, and the
  `layout*.md` row that justifies it; report drift as a separate follow-up.
- **Creation** — the chosen `project_type`, the rendered tree (or pretend-mode
  preview), and the outstanding post-scaffold steps.
- **Migration** — a reviewable source→destination move plan with per-move
  risk, held before any tracked file changes.
- **Lifecycle** — the admission decision (routine vs tracked) and the artifact
  touched (board item, handoff, review, or `LOG.md` closure), with exact
  validation.
- **Handoffs** — board operations to `todo-board`; instruction-file authoring to
  `project-instructions`; current project-reference craft to
  `project-reference-docs`; code changes to the language discipline skills;
  quality review to `skill-maintenance`; wiring to `brain-agent-system`.

## References

- `references/layout.md` — workspace root, generic template, `dev/` grammar,
  temp-file placement, agent-config directories.
- `references/layout-r.md` — R package layout (`R/`, `man/`, `tests/testthat/`,
  `vignettes/`, `inst/`).
- `references/layout-python.md` — Python `src/`-layout package / tool.
- `references/layout-hybrid.md` — co-equal R + Python project (`pixi.toml`,
  dual test trees, `python/`).
- `references/workflow.md` — admission gate, handoff, multi-agent partitioning,
  validation, closure promotion, and review. Board operations themselves live in
  the `todo-board` skill.
- `references/scaffolding.md` — Copier `copy` / `update`, `project_type`
  choice, dry runs, and post-scaffold checklist.
- `references/migration.md` — plan-first, non-destructive adaptation of an
  existing project.
- `assets/` — `handoff.md`, `review.md`: per-event templates the workflow
  materializes at handoff / review. The born-with `dev/README.md`,
  `dev/TODO.base`, and `dev/LOG.md` are single-sourced under `template/dev/`;
  board notes are scaffolded through `todo-board`, not from an asset.
- `template/` — the unified Copier template (`project_type`: generic, r,
  python, hybrid).
