# Day-to-day project workflow

The lean task/handoff/review/closure lifecycle. Git and Markdown are the shared
control plane; runtime conversations, task lists, and memories are execution
aids, not the record. Load this for any lifecycle request — it must not pull in
layout variants or Copier mechanics.

Templates referenced below live in `assets/`.

---

## Stage 0 — Admission gate

Before assigning a task ID, ask:

> Will this work need to remain visible after the current focused session,
> independently of its Git diff?

Track the work when **any** apply:

- it will likely span sessions;
- it has multiple meaningful stages or an approval / review gate;
- it is blocked by a dependency or external decision;
- multiple agents, worktrees, or languages must be coordinated;
- it carries consequential scientific, methodological, architectural, or
  reproducibility decisions;
- failure or abandonment should stay visible; or
- the owner explicitly asks to track it.

Treat work as **routine** when it is small, immediately completable, needs no
handoff or blocker tracking, introduces no consequential independent rationale,
and is fully explained by tests, docs, the diff, and Git history.

When every change becomes a task, re-apply this gate and strip ceremony from
routine work. When important work has bypassed the board, admit it as soon as
continued visibility becomes necessary.

---

## Stage 1A — Routine work (no artifacts)

```
request → inspect → change → validate → commit / report
```

Create no task ID, board item, or draft note. If routine work
exposes a larger issue, finish the safe local change and apply the admission
gate to the follow-up. If it reveals a reusable lesson, update the right
durable document directly (see promotion table).

---

## Stage 1B — Admit a tracked task

Use the `todo-board` skill to add the item — it owns the board mechanic
(ID allocation, `backlog` / `active` / `blocked` states, `queue` ordering, the
Overview callout, worktree reservation). It writes one note to `dev/tasks/`; the
`dev/TODO.base` or generated `dev/TODO.md` view follows from it.

Long-form backing material for the task goes in `dev/drafts/`, pointed at by the
note's `doc:` field — see Stage 2. Load `todo-board` for anything about the board
itself; this reference covers only what surrounds it.

---

## Stage 2 — Work and hand off

Create `dev/drafts/<task-id>-<slug>.md` **only** when information must survive
the current conversation or pass between sessions, runtimes, or agents. Keep
decisions, checkpoints, evidence pointers, and open issues — not a transcript.
Template: `assets/handoff.md`.

A handoff note that changes runtime or session must state:

- objective;
- current state;
- settled decisions and constraints;
- branch / worktree and relevant files;
- validation already performed and exact results;
- one concrete next action; and
- blockers or stop conditions.

Use the project-root `.tmp/` (gitignored) for disposable logs, generated
reports, and scratch.
Use `dev/scripts/` for tracked developer and exploratory scripts worth sharing.
Casual reasoning that need not survive the session stays in the conversation and
creates no file. If a handoff is incomplete, stop and reconstruct state from
Git, tests, and artifacts before editing.

---

## Stage 3 — Multi-agent work (when it pays)

Every multi-agent run has one orchestrator. Reusable multi-stage processes live
in `dev/workflows/<slug>.md` and define tool-neutral role owners, inputs,
outputs, and observable gates. Runtime-specific definitions under `.claude/` and
`.codex/` are thin adapters, never a second source of project decisions.

Use extra agents only for substantial, self-contained exploration,
implementation, testing, review, or competing hypotheses. Avoid them for quick
fixes, sequential same-file work, and tasks needing continuous shared context.

For concurrent writes: one branch and worktree per agent; partition files
before work begins; prevent concurrent edits to the same files; separate
consequential implementation from review; land verified changes sequentially
through the orchestrator. If agents collide, stop writes, preserve each branch,
repartition, then integrate sequentially.

---

## Stage 4 — Validate

Run the narrowest relevant documented checks first, then broader checks
proportional to risk. Scientific work records method-specific validation,
assumptions, and evidence alongside software checks. Report exact commands or
checks and their outcomes — never only "validated" or "looks correct."

---

## Stage 5 — Close and promote

At task closure:

1. Route each durable lesson to one authoritative destination (table below).
   Closing removes the task note, so anything that must outlive the item needs a
   home **before** you close — a decision record, `AGENTS.md`, the changelog, or
   a follow-up item. Git history keeps the rest recoverable.
2. If the task shipped a user-facing feature or behaviour change, add one
   feature-level line to the root changelog — `CHANGELOG.md`, or `NEWS.md` for R
   packages — under `[Unreleased]` / the development version, linking the
   decision record instead of duplicating detail. Skip for internal-only work.
3. Add admitted follow-ups through `todo-board`.
4. Before the task's transient drafts go, **grep the repo for each filename**. A
   note that a test, module, config, or tracked document cites is
   source-of-record, not a draft: promote it to a durable location and update
   every citation in the same commit. Never let closure delete it. Citations
   usually live in docstrings and prose, so deleting one breaks provenance
   silently and no test fails. Clear the note's `doc:` field to keep a draft
   deliberately.
5. Close through `todo-board` — it appends one `dev/LOG.md` row, `git rm`s
   the task note together with its eligible tracked `doc:` draft, and compacts
   the queue. Use `--outcome dropped` or `superseded` for an abandoned item.
6. Commit implementation and closure together where practical, adding
   `Task: <task-id>` to the commit body.

Deliberately stopped work closes with `--outcome dropped`; when the reason would
prevent repeated investigation, record it where it will be found — a decision
record or the relevant document — not in the task note, which the close removes.

---

## Stage 6 — Review

Two classes:

- a **periodic** project-health review at a project cadence (monthly default);
- a **milestone** review at releases, model / analysis freezes, manuscript
  submissions, major data updates, or comparable boundaries.

A review is normally routine and produces a concise record under
`dev/reviews/` (template: `assets/review.md`): evidence checked, material
findings, actions, decisions / lessons, and the next review trigger. "No
material findings" is valid. It becomes a tracked task only if conducting the
review itself passes the admission gate.

During a review, sweep `dev/drafts/`: every tracked temporary file must link to
a live task or workflow run — promote, renew, or delete orphaned material. Fix
routine findings directly; admit only work that crosses the task gate.

---

## Improvement promotion

Route each lesson once, then link rather than copy it into several documents.

| Finding | Authoritative destination |
|---|---|
| One-off implementation detail | Git history only |
| User-facing feature or behaviour change | Root `CHANGELOG.md` (or `NEWS.md` for R packages) |
| Repeated agent mistake | `AGENTS.md` (via `project-instructions`) |
| Stable agent-facing convention | `AGENTS.md` (via `project-instructions`) |
| Stable human-facing convention, maintainer, architecture, or operational reference | `dev/reference/` (via `project-reference-docs`) |
| Consequential technical / scientific choice | `dev/decisions/` (via `design-document`) |
| Repeatable multi-stage procedure | `dev/workflows/` (maintained-current) |
| Milestone-specific design, validation, or review snapshot | `dev/milestones/` or `dev/reviews/` (frozen-with-supersession) |
| New unfinished work | A `dev/tasks/` board item (through `todo-board`), only after admission |
| Reusable cross-project lesson | Candidate for promotion into the brain |

---

## Acceptance signals

The workflow is healthy when:

- an agent starting from the repo can identify live tracked work without reading
  conversation history;
- a routine small fix completes with no task artifacts;
- an admitted task has exactly one `dev/tasks/` note and, on closure, one
  `dev/LOG.md` row and no stale draft;
- a handoff lets the next runtime continue without the previous transcript;
- validation records name exact checks and outcomes;
- consequential decisions carry alternatives and consequences in `dev/decisions/`;
- Claude and Codex receive the same core guidance; and
- concurrent writing agents never share a branch or worktree.
