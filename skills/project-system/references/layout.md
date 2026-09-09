# Project layout — generic

Placement conventions for repositories under `workspace/<project>/`,
independent of any scaffolding tool. Load this whenever a placement decision
comes up. Language-specific additions stack on top of this file:

- R packages → `layout-r.md`
- Python packages / tools → `layout-python.md`
- Co-equal R + Python → `layout-hybrid.md`

Each language file only adds the parts that diverge; it assumes this generic
template applies.

---

## Workspace root (`workspace/`)

```
workspace/
├── <project-name>/          # Active projects (R packages, Python tools, mixed)
├── _shared/                 # Cross-project shared assets and prompts
├── _incubator/              # Early-stage / experimental projects
├── _workbench/              # Standalone outputs (notebooks, decks, write-ups)
└── _vaults/                 # Obsidian knowledge vaults
```

**Naming:**
- Active projects: `lowercase-kebab-case` (e.g. `weathergenr`, `hydrokit`).
  R packages are the ecosystem exception — the on-disk directory may match the
  CRAN package name (dotted / mixed-case) via the `project_slug`.
- Workspace-level utilities: `_underscore-prefix` (e.g. `_shared`).
- A project graduates from `_incubator/` to a top-level directory once it has a
  `DESCRIPTION` / `pyproject.toml`, tests, and a `CLAUDE.md`.

---

## Generic project template

The base structure common to every project regardless of language. Create
directories only when first needed — except the core instruction and
task-board files, which exist from the start.

```
<project>/
├── AGENTS.md                # Canonical agent instructions (authored via project-instructions)
├── CLAUDE.md                # Thin import: @AGENTS.md + Claude-only additions
├── README.md
├── CHANGELOG.md             # Notable feature / behaviour changes (R packages use NEWS.md instead)
├── LICENSE
├── .gitignore
├── .tmp/                    # ALL disposable scratch, one place, gitignored
│
│  # ── Agent configuration ──
├── .claude/
│   └── agent-manifest.yml   # Project activation source (tracked)
│
│  # ── Runtime adapters (activation-managed; gitignored) ──
├── .agents/skills/          # Non-Claude agent frameworks
├── .claude/                 # Claude Code / Cowork (generated contents)
│   ├── settings.local.json
│   └── skills/
├── .codex/                  # Codex config and generated role adapters
│   ├── config.toml
│   └── agents/
│
│  # ── Source & tests (see language references) ──
├── src/                     # Primary source (Python src-layout; R uses R/)
├── tests/                   # Automated tests
│
├── output/                  # Generated results, figures, model outputs (gitignored; created when first produced)
│
│  # ── Development process (language-agnostic, never shipped) ──
└── dev/
    ├── README.md            # What dev/ is and how the workflow uses it
    ├── TODO.base            # Open-work board rendered live by Obsidian (Obsidian projects)
    ├── TODO.md              # Open-work board as a generated read-only table (non-Obsidian projects)
    ├── LOG.md               # Closed-work ledger — one row per closed item
    ├── tasks/               # Open board items — one t*.md note each
    ├── drafts/              # Ephemeral task-backing notes & handoffs (pruned on ship)
    ├── decisions/           # Architectural / scientific decision records
    ├── reviews/             # Periodic and milestone review summaries
    ├── reference/           # Maintained-current project references
    ├── milestones/          # Frozen milestone records and validation snapshots
    ├── workflows/           # Reusable multi-stage process definitions
    └── scripts/             # Runnable developer scripts + exploratory one-offs
```

### `dev/` sub-folder grammar

| Sub-folder | Contents | Tracked? |
|---|---|---|
| `dev/README.md` | Orientation: what `dev/` holds, pointer to the `project-system` skill | yes |
| `dev/TODO.base` | Obsidian view of the open board (Obsidian projects only) | yes |
| `dev/TODO.md` | Generated read-only view of the open board (non-Obsidian projects only); written through the `todo-board` skill, never hand-edited | yes |
| `dev/LOG.md` | Closed-work ledger — append-only; one `Closed` · `ID` · `Item` · `Area` row per item closed off the board | yes |
| `dev/tasks/` | The board itself — one note per **open** item, `t<YYMMDDHHMM>[letter]-<slug>.md` (legacy IDs accepted); `git rm`ed at closure | yes while live |
| `dev/drafts/` | Temporary task-backing notes and handoffs; `t<id>-<slug>.md` or dated `YYYY-MM-DD-<slug>.md`; promote or prune at closure | yes while live |
| `dev/decisions/` | Decisions with context, alternatives, consequences (`0001-<slug>.md`); lifecycle declared by `design-document` | yes |
| `dev/reviews/` | Frozen periodic or milestone review summaries; later reviews get new files | yes |
| `dev/reference/` | Maintained-current rules and descriptions of how the project is put together; carries no narrative history | yes |
| `dev/milestones/` | Frozen milestone snapshots: accepted designs, review records, validation notes; supersede rather than freshen | yes |
| `dev/workflows/` | Maintained-current tool-neutral multi-stage process definitions (roles, inputs, outputs, gates) | yes |
| `dev/scripts/` | Runnable developer scripts (`lint.R`, `profile.py`) + exploratory one-offs worth sharing | yes |

`dev/tasks/` and `dev/reviews/` are **flat** — the `t<YYMMDDHHMM>[letter]` task IDs
already sort chronologically as filenames, and `dev/tasks/` only ever holds live
items. Shard `dev/reviews/` into `<year>/` subfolders only if it grows unwieldy
(a volume a solo project rarely reaches).
Generated results (figures, model outputs) go in the **project-root `output/`**
(gitignored) — deliverables, distinct from `.tmp/` scratch. Nothing under `dev/`
is a place to park disposables.

`dev/tasks/`, `dev/drafts/`, `dev/decisions/`, and the `LOG.md` ledger mirror the
brain repo's own grammar, so `todo-board`, `design-document`, `design-audit`, and
`task-brief` write to the same paths whether invoked here or in the brain. The
board mechanic (ID scheme, states, queue, closure) belongs to `todo-board`; the
surrounding lifecycle is in `workflow.md` and its Markdown templates in `assets/`.

**Four lifecycle policies; every document selects one.** Lifecycle describes
how a file changes, while its folder describes what question it answers.

| Policy | Update rule | Typical homes |
|---|---|---|
| `maintained-current` | Rewrite in place so the body states current truth; move historical narrative elsewhere | `dev/reference/`, `dev/workflows/`, agent instructions |
| `append-only` | Add events or revisions without freshening earlier entries | `dev/LOG.md`, changelogs, revision logs |
| `frozen-with-supersession` | Leave the accepted snapshot intact; create and link a successor when it is replaced | `dev/milestones/`, `dev/reviews/`, explicitly frozen decisions |
| `temporary` | Keep only while live work needs it; promote durable content, then prune | `dev/drafts/`, project-root `.tmp/` |

Do not infer lifecycle from permanence: both a current reference and a frozen
review are durable, but one is maintained and the other is historical. A
reference that describes superseded practice is stale; a frozen record whose
paths aged is evidence of its time, not a maintenance target. `project-reference-docs`
governs maintained-current content, `project-instructions` governs agent
instructions, and artifact-specific skills may select a stricter policy.

> **Cross-project prompts** belong in `_shared/prompts/`, not `dev/`. Use a
> project-local location only for prompts tuned to this project's architecture.

### Temporary files

Three categories, three rules:

1. **Tool-generated** — let the tool write to its conventional location and
   gitignore it; don't relocate. `.pytest_cache/`, `.ruff_cache/`, and friends
   stay where their tool puts them; redirecting them buys nothing and surprises
   anyone who knows the tool.
2. **Developer intermediates** — scratch exports, quick plots, temp data, probe
   output, `pytest --basetemp` targets → the project-root **`.tmp/`**, one
   directory, gitignored, never committed.
3. **Test baselines** — `tests/testthat/_snaps/` (testthat snapshots) are
   **committed**; they are expected-output baselines, not throwaway files.

**One scratch directory, at the project root, and ignore it.** Two rules, both
learned the hard way:

- **Put it at the root, not inside `dev/`.** A scratch folder nested in a
  documented process tree reads as part of the process, so it accumulates things
  that are not disposable — and it does not stop tools or agents from choosing
  their own root-level scratch anyway. You then have two, and the one nobody
  documented is the one nobody ignored.
- **Ignored, not merely untracked.** An untracked scratch directory is one
  `git add -A` from being committed. Check with `git check-ignore -v .tmp`, not
  by reading `git status` and seeing it listed as untracked — that listing is
  the symptom, not the safeguard.

The project `.gitignore` is the primary control. Language baselines are in the
language references.

---

## `AGENTS.md` / `CLAUDE.md`

Every project carries both. `AGENTS.md` is canonical; `CLAUDE.md` is a thin
`@AGENTS.md` import plus any Claude-only additions. Keep project instructions
lean: the task admission gate, live-board authority, draft-note cleanup rule,
and a pointer to this skill — not a copy of the full workflow or the layout
references. Author the prose and policy with `project-instructions`; this skill
only places the files and names the lean gate they should carry.

`AGENTS.md` should document, at minimum: overview; exact build / test / lint
commands; architecture and module map; testing layout; and any hard
constraints or non-obvious conventions.

---

## Agent configuration

`.claude/agent-manifest.yml` is the tracked activation source, shared by every
runtime. `.agents/`, `.codex/`, and the generated contents of `.claude/` are
populated by the activation system and gitignored — the ignore exempts the
manifest (`.claude/*` plus `!.claude/agent-manifest.yml`) rather than swallowing
the whole directory. Do not add, remove, or rename generated skill or role
adapters by hand.
