# Migrating an existing project

Adapting an existing project toward the `project-system` conventions. Migration
is **plan-first and non-destructive**: audit, propose a reviewable move plan,
get approval, then apply. Never move tracked files as a side effect of unrelated
work.

Load `layout.md` (and the relevant language variant) alongside this file to know
the target structure.

---

## 1. Audit before proposing

Inventory the current layout against the target:

- Which core files are missing (`AGENTS.md`, `CLAUDE.md`, `dev/README.md`,
  `dev/LOG.md`, and the board view — `dev/TODO.base` or a generated
  `dev/TODO.md`)?
- Does a `dev/` tree exist, and does its grammar match `layout.md`
  (`drafts/`, `tasks/`, `decisions/`, `reviews/`, `workflows/`, `scripts/`)?
- Is scratch a single gitignored `.tmp/` at the project root — not `dev/tmp/`,
  and not a second untracked-but-unignored directory alongside it?
- Is project activation sourced from a tracked `.claude/agent-manifest.yml`?
  Are the generated `.agents/`, `.codex/`, and `.claude/` contents ignored
  rather than committed — while the manifest itself stays tracked?
- Is the language layout consistent with `layout-r.md` / `layout-python.md` /
  `layout-hybrid.md`, or is it internally consistent but different?
- Where are temp files, scratch, and generated outputs landing today?

**Respect an existing, internally consistent convention.** If the project's own
layout is coherent and differs from the reference, follow the project — do not
refactor to match the reference as a side effect. Surface the divergence as a
finding; let the owner decide.

---

## 2. Produce a reviewable plan

Write the plan to `dev/drafts/<task-id>-migration.md` (this is tracked work —
admit a task first if it crosses the gate). The plan states, per change:

- source path → destination path (or "create");
- why the move is needed;
- migration risk: imports, links, tests, docs, or citations that a move could
  break; and
- whether the step is additive (safe) or a move/rename (needs approval).

Additive steps — creating `dev/README.md`, a seeded `dev/LOG.md`, the board
view, empty `dev/` sub-folders, a missing `.gitignore` entry — are low-risk and
can proceed once
the plan is approved. Moves and renames of tracked files are held until the
owner approves the specific plan.

A project whose `.gitignore` swallows all of `.claude/` leaves its manifest
untracked. Narrow the rule to `.claude/*` plus `!.claude/agent-manifest.yml`,
then `git add` the manifest — an ignore edit is additive, but committing a
previously untracked manifest is a tracked-file change and follows the same
approval gate.

Scaffolding onto an existing project uses `copier copy --pretend` first;
`_skip_if_exists` protects `DESCRIPTION` and `*.Rproj`, and any other collision
is shown as a diff and requires explicit approval before overwrite.

---

## 3. Apply in reviewable increments

- Apply additive structure first; commit it separately from any moves.
- Apply approved moves in small, self-contained commits, each with the import /
  link / test fixups it requires, so a reviewer can follow the diff.
- Re-run the project's validation after moves that touch imports or tests, and
  record exact results.
- After agent-manifest changes, run
  `brain status --agent-system --project PATH`; do not substitute the global
  workspace/user status for the selected project's activation check.
- Report drift you chose not to migrate as a follow-up, not a silent omission.

---

## 4. Stop conditions

- Stop before any move if the plan is unapproved.
- Stop if a move would break a citation or external reference you cannot fix in
  the same change.
- If scaffolding or a move would overwrite existing work, stop, show the
  proposed diff, and require explicit approval before writing.

---

## Verification

- A migration produced a written plan before any tracked path changed.
- Moves were approved, incremental, and paired with their fixups and validation.
- Existing internally-consistent conventions were preserved unless the owner
  chose otherwise.
- No file was moved as a side effect of an unrelated task.
