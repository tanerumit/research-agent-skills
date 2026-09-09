---
name: todo-board
description: >
  Use when setting up or operating a lightweight, project-agnostic TODO board:
  note-per-item under dev/tasks/, a LOG.md ledger, and the standalone
  `todoboard` CLI. Trigger when scaffolding a board; adding, advancing, closing,
  ordering, or bundling items; setting backlog, active, or blocked state; recording a
  known issue or accepted trade-off that needs visibility but no action;
  linking tasks to branches; reconciling live worktrees; or regenerating
  dev/TODO.md. Invoke to vendor the board CLI. Not project setup/layout
  (project-system) or cross-project aggregation.
theme: process
version: v0.20.0
---

# Todo board

## Scope

A **portable, project-agnostic lightweight task board** and the standalone `todoboard` CLI that drives it. One note per tracked item under `dev/tasks/`, closure into a `dev/LOG.md` ledger, and an open → advance → close loop — the same mechanic the brain uses, extracted so any repo can run it with **no `brain.py` or brain-repo dependency** (ADR 0019).

The **view** is the only per-project variable: an Obsidian `.base` renders it live where Obsidian is used, otherwise the CLI regenerates a read-only `dev/TODO.md` table on every mutation. A project picks one by creating that file or not.

The skill owns the *workflow contract* (what to track, the states, the loop) and ships the CLI. It does **not** own a particular project's board content, project scaffolding or migration (`project-system` is a consumer), or cross-project aggregation.

## When to use

- Standing up a board in a project (`dev/tasks/` + `dev/LOG.md`) and running the day-to-day loop.
- Scaffolding a new item, picking the next one to advance, or closing one.
- Deciding whether a piece of work earns a board item, or whether several small pieces are one bundled item instead.
- Setting an item's state (`backlog` → `active` → `blocked`), or reordering the queue.
- Linking an open item to its Git branch and finding live worktrees without a matching task.
- Regenerating the `dev/TODO.md` table in a non-Obsidian project.

## The model

- **Note-per-item.** `dev/tasks/t<YYMMDDHHMM>[letter]-<slug>.md` — frontmatter is the row; the body opens with an Overview callout and a `## Progress` checklist, then is free-form working draft. New IDs use the local creation minute; the first item has no suffix and a same-minute collision adds `a`, then `b`. Legacy `t<YYMMDD><letter>` IDs stay valid forever and are never renamed. Long-form backing material lives in `dev/drafts/`, pointed at by the note's `doc:` field. Body contract: `references/note-anatomy.md`.
- **Two item types.** `todo-item` (default) is work intended to be done — Overview carries What / Why / Effort, `## Progress` required, participates in `queue`, `next`, and `backlog`/`active`/`blocked`. `watch-item` is something true about the system that needs durable visibility but no action — Overview carries What / Why / **Trigger**, no `## Progress`, no `queue`, no `status`, and `next` never returns one. Both share one ID space and one directory deliberately.
- **State = the `status` field.** `backlog` (default) · `active` (being worked) · `blocked` (can't advance until something clears). `next` skips `blocked`. Completeness lives in the `## Progress` checklist, never in frontmatter.
- **Queue ordering.** Items sort by `queue` (lowest first; unranked last). A rank may hold several items — it is a tier, not a slot. Closing an item compacts the ranks below it only when the close leaves its own rank EMPTY.
- **Origin.** Optional `origin:` names the milestone, phase, release or campaign an item fell out of — *area is where the work lives; origin is what it is left over from*. Blank means "no owning bundle", never "not filled in yet".
- **Branch linkage.** Optional `branch:` records the portable Git ref carrying unfinished work. Store no worktree path in tracked metadata: `todoboard worktrees` discovers machine-specific paths live.
- **Closure = `LOG.md` + git.** `done` appends a one-line ledger row and `git rm`s the note, transferring `ID`, `Item`, and `Area` into the ledger and adding `Closed`. Shipped is the implicit default; `dropped` and `superseded` add a marker to the Item cell.

Routing a new arrival — admission gate, choosing the type, whether to bundle: `references/admission-and-types.md`.

## Invariants

These hold whether or not any reference below is loaded.

- **`done` deletes.** It `git rm`s the note, and when `doc:` safely identifies an existing tracked Markdown file under `dev/drafts/`, that draft goes in the same `git rm`. Basename wikilinks resolve only into `dev/drafts/`; unresolved or shared links are preserved and reported; unsafe, missing explicit, or untracked targets abort before mutation. Commit an untracked draft before closing, or clear `doc:` to keep it.
- **Compaction is conditional.** `done` shifts the lower ranks up only when the closed item was the sole occupant of its rank. A rank holding several items is a deliberate tier, and compacting a close that did not empty it promotes every lower tier by one — merging two tiers into one and discarding an ordering the board was carrying, with nothing on screen to say so. When the rank survives the close, `done` reports the skip (`kept rank #N still holds M item(s)`) rather than passing over it silently.
- **`done` appends unconditionally.** It does not detect a `LOG.md` row that already exists, so closing an item whose row landed by another route duplicates the ledger — and the row it writes is title-only, which is the weaker of the two. When the row is already there (the work shipped on a branch that could not remove the note, because another lane or worktree claimed `dev/tasks/`), close with `git rm` + `render` instead and say so in the commit message, so the next reader does not see a hand-rolled closure with no reason. Confirm first that `done`'s other side effects are nil for that item — an empty `queue:` (no compaction) and no `doc:` (no draft cleanup); if either is set, do that part by hand.
- **The ledger row is an index, not a record.** Keep a closed item's `Item` cell to at most three short sentences in plain language: what closed, why, and where anything durable now lives. A finding worth keeping — a measurement, an owner ruling, a defect class, a tolerance — goes to its own home first (a reference doc, a test, an ADR, a follow-on note) and the row points there. `done` carries the note's title across; write the rest deliberately, because a row that has grown into a post-mortem is a lesson with nowhere else to live rather than a formatting problem.
- **Ticking every box closes nothing.** The checklist is evidence for a human, never a state source: it does not flip `status:` and does not close the item. Closure is an explicit `done` call.
- **Reserve an ID on the trunk, once.** When Git workflow requires an isolation worktree, add and commit the task note on the trunk first, then create the worktree from that commit — a valid coordination commit, not a partial implementation. Never allocate an ID independently inside a linked worktree.
- **Never bundle a piece cited by ID** from code, tests, or another document. An ID that dissolves into a checklist line breaks every citation pointing at it, so that piece keeps its own note however small it is.
- **The notes are the source of truth; `dev/TODO.md` is generated** (its banner says so). `add` and `done` regenerate it where it exists. Hand-edit a note and re-`render`; never edit the table.
- **Board commands run at lifecycle transitions, not as a commentary hook.** Add once when the work first meets the admission gate, reserve once when isolation requires it, revise only on a material status/queue/branch/progress/scope change, close once. A turn that only reports status touches the board not at all.
- **A watch-item's recorded cause is marked measured or inferred.** Re-derive an inferred cause on the next visit rather than reproducing the symptom against it; reproducing confirms the item is live and leaves the explanation untested.
- **A `watch-item` without an observable Trigger is misfiled** — it is either work (`todo-item`) or nothing (delete it; the diff and Git history carry it).

## The CLI (`todoboard`)

Run `python -m todoboard <verb>` (with the skill dir on `sys.path`), or via a host wrapper. In the brain the wrapper is `brain todo new | next | done | list | render | worktrees` (mapping `new`→`add`). The board root is resolved by walking up from the cwd to a `dev/tasks/` dir, or `--root`.

| Verb | Does |
|---|---|
| `add "<title>"` | scaffold an item (`--effort`, `--area`, `--origin`, `--queue`, `--branch`, `--slug`, `--status`, `--what`, `--why`); atomically reserves a minute-stamped collision-free ID across Git worktrees and writes the note (`status: backlog`). `--type watch-item` with `--trigger` writes the other template instead — no status, effort, queue or Progress |
| `next` | print the lowest-`queue` **advanceable** item (skips `blocked`); `--json` |
| `done <id>` | close into `dev/LOG.md`, remove the note and eligible tracked `doc:` draft, compact the queue; optionally mark `--outcome dropped` or `superseded` |
| `list` | open items by queue (`--area`, `--origin`, `--status`, `--type`, `--json`); `--type` defaults to `todo-item`, so a bare `list` still means "the work" |
| `render` | regenerate the read-only `dev/TODO.md` table from the notes (idempotent). `add` and `done` call it themselves when that file exists, so this verb is for a first render, a repair, or a hand-edited note |
| `worktrees` | reconcile optional task `branch:` fields with registered Git worktrees; return nonzero for untracked worktrees or missing links; `--json` |

The mechanical steps (id derivation, note write, closure, table render) are the CLI's; the interactive judgment (deriving a good title/slug/Overview, confirming scope, doing the work) stays with the agent or human driving it.

## Activation & vendoring (ADR 0003)

The `todoboard/` package ships **at the root of this skill bundle**, not under a `scripts/` subdirectory — the same placement as the `console-formatting` skill's `console.py`. That is deliberate: the package is importable as `todoboard` and runnable as `python -m todoboard` the moment the skill directory is on `sys.path`, with no path juggling in the host, and it travels with the skill as one vendored unit. The skill is its single capability owner and the package has no brain-repo dependency, which is what earns it a place inside the bundle at all.

A consuming project vendors the skill via an ADR 0003 pin; a host that runs the CLI puts the skill dir on `sys.path` and imports `todoboard` from a thin wrapper script of its own. Updating the upstream copy never changes a project's pinned one until it re-syncs.

## Verification

Round-trip `add` → `next` → `done` on a scratch `--root`, confirm `render` is idempotent and the view agrees with the notes, and run `python -m pytest todoboard/` plus `grep -rn "brain" todoboard/` (which must find nothing). Full checklist and the failure signals to expect: `references/verification.md`.

## Output

Report what changed on the board, not what the CLI printed:

- The verb run, the item ID, and the note path — `add` and `done` print both.
- Which board files the mutation touched: the note, `dev/LOG.md`, and `dev/TODO.md` where the project has one. Name the regenerated table explicitly, because it must be committed with the note that caused it.
- Any state that changed by side effect: queue compaction on close, a removed `doc:` draft, a preserved link the closure declined to remove.
- What the CLI refused, verbatim, and what was left untouched as a result.
- For a scaffolded item, the derived title and slug, so a wrong derivation can be corrected before the item is worked.

## Non-goals

- **A specific project's board content** — the items themselves are data; this skill is the mechanic.
- **Project scaffolding / layout / migration** — `project-system` (a *consumer* of this core), which also owns the `dev/` grammar for a project.
- **Cross-project aggregation** — a separate read-only pointer surface; by the Claude Code primary-directory constraint (ADR 0019) it can never be an execution surface.
- **CLI output-design craft** — `console-formatting`.

## References

Load one when its question comes up, not before.

- `references/note-anatomy.md` — the Overview callout and `## Progress` rules, what follows them, and the frontmatter field table. Read when writing or reviewing a note body.
- `references/admission-and-types.md` — the admission gate and where a failing item goes instead, `todo-item` vs `watch-item`, the `origin` field, and the three bundling tests. Read when something new arrives at the board.
- `references/views.md` — the Obsidian `.base` and the generated `dev/TODO.md`, their shared column surface, and the opt-in rules. Read when adopting, changing, or debugging a view.
- `references/verification.md` — the full closeout checklist and the failure signals with their causes.
- The board's architecture — one rich core, with the view as the only per-project variable — is settled; the reasoning and the build-time decision log live with the skill's authoring repository, not in a consuming project.
- `todoboard/` — the CLI package that ships with this skill; run its test suite (`todoboard/tests/`) to verify a vendored copy.
