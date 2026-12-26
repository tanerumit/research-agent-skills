# Project layout — generic

Shared placement conventions for `workspace/<project>/`, independent of scaffolding tools. For source paths, tests, package metadata, and language additions, also load the applicable section of [code-layouts.md](code-layouts.md).

Use this map for new or adopting projects. Retain coherent existing conventions unless migration has a concrete benefit.

---

## Workspace root (`workspace/`)

Place each repository directly under `workspace/`; its instructions classify work within it. Use `lowercase-kebab-case` (e.g. `weathergenr`, `hydrokit`). R packages may instead match their dotted or mixed-case CRAN name through `project_slug`.

Keep Git repositories, environments, package libraries and folders containing links out of cloud-synced folders such as OneDrive or Dropbox; reports, papers and finished data may live there. Archive a finished repository outside the synced folder, or export only its deliverables. [disposable-state.md](disposable-state.md#archive-or-remove-a-project-folder) owns the checks before archiving or deleting one.

---

## Generic project template

Possible homes, created only when needed. Copier's `brain_activation` and `board_view` choices select optional integrations.

```
<project>/
├── AGENTS.md                # Canonical agent instructions (authored via project-instructions)
├── README.md
├── STATUS.md                # Optional ignored per-worktree lane status; workflow.md owns its rules
├── CHANGELOG.md             # Notable feature / behaviour changes (R packages use NEWS.md instead)
├── LICENSE
├── .gitignore
├── .gitattributes           # Portable text line endings
├── .git-workflow.yml        # Git workflow policy
├── .agent-env.yml           # Launcher runtime selection
├── .tmp/                    # Shared tool state and scratch without a task, gitignored
│
│  # ── Optional Brain activation ──
├── .agent-system/
│   └── agent-manifest.yml   # Tracked when Brain activation is selected
│
│  # ── Runtime adapters (only when activation is selected) ──
├── .agents/skills/          # Non-Claude agent frameworks
├── .claude/                 # Claude Code / Cowork (generated contents)
│   ├── settings.local.json
│   ├── agents/
│   └── skills/
├── .codex/                  # Codex config and generated role adapters
│   ├── config.toml
│   └── agents/
├── .github/agents/          # Copilot role adapters
│
│  # ── Source & tests (see language references) ──
├── src/                     # Primary source (Python src-layout; R uses R/)
├── tests/                   # Automated tests
├── docs/                    # Authored project documentation; R packages reserve for pkgdown
│
├── references/              # Project-specific external documents and figures
├── output/                  # Generated results (gitignored; created when needed)
│
│  # ── Development process (language-agnostic, never shipped) ──
└── dev/
    ├── README.md            # Orientation and pointers to current guidance
    ├── TODO.base            # Optional Obsidian board view, generated after adoption
    ├── TODO.md              # Optional Markdown board view, generated after adoption
    ├── LOG.md               # Retained pre-adoption ledger; never scaffolded
    ├── tasks/               # Board notes only when board is installed
    ├── reference/           # Current guidance and reusable procedures
    ├── templates/           # Reusable templates, when needed
    ├── records/             # Created when the first record is needed
    │   ├── decision-history/
    │   ├── milestones/
    │   ├── validation/
    │   └── migrations/
    └── scripts/             # Optional runnable developer scripts
```

### Analysis workspaces

Copier's `analysis` type uses these homes **on demand**; it does not scaffold empty analysis folders. Package projects retain their language layouts in `code-layouts.md`; in particular R package `data/` contains package datasets, and `inst/extdata/` contains bundled files, rather than this analysis split.

```text
config/paths.example.yml    # tracked required machine-path keys; no absolute paths
config/local.yml            # ignored non-secret machine paths; secrets stay in .env
config/runs/                # tracked run and scenario settings
data/README.md              # provenance, licence, retrieval date and external locations per dataset
data/raw/                   # read-only inputs; track only redistributable files <=10 MB each
data/processed/             # ignored reproducible intermediates
scripts/r/ scripts/python/  # analysis code; reusable logic moves here from notebooks
notebooks/                  # exploratory .ipynb/.qmd
reports/                    # report sources; render into output/ or deliverables/
tests/                      # reusable helper tests
output/                     # ignored regenerable results
deliverables/README.md      # tracked curated outputs; producing command and commit for each file
```

Use ignored `config/local.yml` for large or restricted external inputs and document them in `data/README.md`. Scripts validate required keys against `paths.example.yml` and name the local file to edit when a key is missing. Never write analysis results into `data/raw/`. Reproduce processed data and disposable output from tracked code/configuration through documented Pixi tasks. Track curated generated results in `deliverables/`; adopt Git LFS or DVC only when a project requires data versioning. Track `pixi.lock` when an environment exists. Keep Quarto `_freeze/` trackable when used for expensive renders; ignore `.quarto/` and notebook checkpoints. A language-free analysis workspace has no Pixi manifest. Python packages do not acquire analysis homes by default.

### Project status

`STATUS.md` is a conventional naming exception; reuse an established equivalent. [workflow.md](workflow.md#project-status-and-continuity) owns adoption, tracking/ignore policy, updates, resumption, and retention. Applicable repository instructions override its defaults.

### External reference material

Root `references/` holds external reports, papers, manuals, maps, and figures for consultation; `dev/reference/` holds operating guidance. Start flat; add `documents/` or `figures/` when useful. An optional README indexes source, link, and relevance. Point portably to canonical Brain sources instead of copying them; exclude consultation-only material from packages.

Put authored explanations in project documentation, calculation inputs in raw data, and generated results in `output/`. Respect language conventions: R package `docs/` may be generated pkgdown output.

### `dev/` sub-folder grammar

This is the adopting project's machine-read grammar. Other skills point here; `dev/README.md` declares local exceptions.

An adopted persistent board nests new notes at `dev/tasks/t943/t943-description.md`; existing flat notes keep their IDs, and the todo-board CLI moves closed task folders to `dev/tasks/_completed/`. Follow todo-board's adoption contract for main-checkout authority and worktree links; never create branch-local copies. After closure, follow **Task scratch layout** below to remove the closed task's scratch directory.

A new board adopts directly (`todo-board` `references/persistent-adoption.md` § New board); the scaffold ships only an empty `dev/tasks/`. A pre-adoption board, with flat `dev/tasks/t<id>-<slug>.md` notes, a `dev/LOG.md` ledger and no `.board.yml`, stays unmutated until todo-board's cutover; its flat notes and ledger are retained. Existing `dev/drafts/` links remain valid during migration.

| Path | Contents | Lifecycle |
|---|---|---|
| `dev/README.md` | Orientation, home map and pointers to owning guidance | maintained-current |
| `dev/TODO.base` / `dev/TODO.md` | Obsidian board view or generated read-only table | derived view |
| `dev/LOG.md` | Pre-adoption closure ledger; no longer appended or scaffolded | retained |
| `dev/tasks/t<id>-<slug>.md` | Legacy canonical identity | retained on adopted boards |
| `dev/tasks/t<id>/` | Canonical nested note and task-owned material | retained on adopted boards |
| `dev/tasks/_completed/t<id>/` | Closed task folder on an adopted board | retained |
| `dev/tasks/.board.yml` | Persistent-board schema and allocation floor | maintained-current |
| `dev/reference/` | Current rules, contracts, and reusable procedures | maintained-current |
| `dev/templates/` | Reusable templates and their usage instructions | maintained-current |
| `dev/records/README.md` | Retained-evidence index and current-owner pointers | maintained-current |
| `dev/records/decision-history/` | Significant historical choices and rationale, with stable cited IDs | frozen-with-supersession |
| `dev/records/milestones/` | Selected milestone designs and acceptance evidence | frozen-with-supersession |
| `dev/records/validation/` | Retained measurements and verification evidence | frozen-with-supersession |
| `dev/records/migrations/` | Relocation maps and immutable-source recovery context | frozen-with-supersession |
| `dev/records/sealed-records.yml` | Optional registry of immutable evidence, when enforced by the project | registry |
| `dev/records/decisions/` | Legacy decision home; preserve cited IDs during deliberate migration | legacy compatibility |
| `dev/records/reviews/` | Legacy retained reviews; triage before migration or disposal | legacy compatibility |
| `dev/scripts/` | Developer-only executables, created when needed | code |

**New material uses current homes, including successors to legacy decisions.** Do not add files under `dev/working/`, `dev/drafts/`, `dev/decisions/`, `dev/reviews/`, `dev/milestones/`, `dev/records/decisions/`, or `dev/records/reviews/`. Preserve existing records, IDs, and citations until deliberate migration; update navigation. Compatibility rows and legacy exceptions recognize retained files, not new destinations. Changing a code-pinned writer requires coordinated migration.

Keep task state in its note and substantial detail in linked sidecars. Before closure, promote needed material and repoint editable citations. `todo-board` owns closure, which retains the task folder and rewrites links to it. Records of a past design-review run are retained evidence; leave them unchanged. Current rules belong in `dev/reference/`; retain cited decision IDs for rationale without making history the source of present compliance.

Create a document only when conversation, Git history, an existing reference, or the task note cannot serve its reader. Temporary task files and active reviews use the task's ID folder; without a board, reuse an existing task home or the minimum warranted record. At closure, promote rules to their current owner, unresolved findings to follow-up work, and selected measurements/acceptance evidence to an existing record home. Retain a complete review only when its exact content has a stated future use.

`software-documentation` owns the topic index, lightweight reference format and replace-in-place maintenance. `design-document` owns historical rationale. Keep reusable templates separate from filled reports. Diagrams, HTML reports and rendered previews follow the task or evidence they describe, not a generic assets folder.

References and records version with the code they describe. A shared board may link only tasks and TODO views to its canonical checkout; `git-workflow` and `todo-board` own that topology.

**Declare exceptions.** List every `dev/` entry outside the grammar in `dev/README.md`'s `## Exceptions` table, including code-pinned baselines, time-limited workflow runs, or shared decisions:

| Path | Owner | Retention | Depends on |
|---|---|---|---|
| `dev/<path>/` | Writer | Growth bound | Command or code pinning the path |

An undeclared entry is drift. Name the pinning code/contract; an exception does not replace migration.

**If adopting the grammar, map legacy folders deliberately.** Use it for new work, then migrate established cited paths separately (`migration.md`):

| Legacy path | Destination |
|---|---|
| `dev/drafts/`, `dev/working/` | Owning task's `dev/tasks/t<id>/`, else promote or discard |
| `dev/decisions/`, `dev/records/decisions/` | Current rules to `dev/reference/`; retained rationale to `dev/records/decision-history/` |
| `dev/reviews/`, `dev/records/reviews/` | Active task; selected durable evidence to its record owner; otherwise discard after citation review |
| `dev/milestones/` | `dev/records/milestones/` |
| `dev/workflows/` | `dev/reference/` |
| Frozen evidence filed in `dev/reference/` | Existing milestone, validation or decision-history owner |

**Infer lifecycle from the document's home and purpose; declare it only when ambiguous.**

| Policy | Update rule | Typical homes |
|---|---|---|
| `maintained-current` | Rewrite in place to state current truth | `dev/reference/`, agent instructions |
| `append-only` | Add events without freshening earlier entries | changelogs |
| `frozen-with-supersession` | Keep accepted snapshot; link successors | `dev/records/`, decisions |
| `temporary` | Retain only while live work needs it; promote, then prune | `.tmp/` |

Adopted-board task folders are retained after closure; only their `.tmp/` scratch is disposable.

The grammar applies when these homes are adopted; a board remains optional.

### Temporary files

Three categories, three rules:

1. **Tool-managed state.** Default reusable caches, runtime state and automatically pruned test runs to `.tmp/cache/<tool>/`. Honor documented repository exceptions. When changing a producer, align its defaults, callers, CI examples and placement checks. Existing caches need a separate cleanup decision.
2. **Work outputs.** Board-task briefs, builds, renders, logs and explicitly located test fixtures belong in `dev/tasks/<id>/.tmp/`. Standalone work uses `.tmp/job/`. Apply this rule to the outputs of scripts and CI examples as well as manual commands. Keep the checkout’s `.tmp/` top level for the job and cache roots unless the repository documents another owner and lifecycle.
3. **Test baselines** — `tests/testthat/_snaps/` (testthat snapshots) are **committed**; they are expected-output baselines, not throwaway files.

**Task ownership determines scratch placement.** Keep the note and tracked working documents (accepted designs, retained evidence) at the task folder's top level; only disposable contents belong inside its `.tmp/`. Exclude `.tmp/` contents from archives. Ignoring grants no deletion authority beyond the cleanup steps below.

**Task scratch layout.** A task's `.tmp/` uses four fixed folders, each created on first use, instead of a new folder per purpose, iteration or agent:

```text
dev/tasks/<id>/
├── <id>-<slug>.md      # note; a "Current files" section lists live entry points
└── .tmp/
    ├── current/        # latest reviewable outputs, stable names, overwritten in place,
    │                   #   beside the script that regenerates them
    ├── checks/<check>/ # latest run of each check (screenshots, results), overwritten per run
    ├── work/           # probes, one-off edit and debug scripts; emptied when a commit lands
    └── handoffs/       # agent briefs and returns; removed once reconciled into the note
```

- Keep one file per deliverable and overwrite it. Earlier versions come from commits and the regenerate script, not numbered copies or sibling folders.
- Point renders at source outputs where they live; never copy project or case outputs into scratch.
- When a page or check becomes current, list it in the note's "Current files" section with its purpose and regeneration command; remove entries that no longer exist.
- Emptying `work/` and `handoffs/` when a commit lands is standing cleanup authority.
- After the task moves to `dev/tasks/_completed/<id>/`, preserve any needed scratch evidence in a tracked record beside the note and verify the copy is readable. Remove the task's `.tmp/` directory within established cleanup authority, then verify it is absent. Follow [Disposable workspace state](disposable-state.md) for boundary and retention checks.

**Taskless scratch.** Work without a board task uses one folder per checkout, `.tmp/job/`, for every intermediate it creates: probes, one-off scripts, previews, PNGs and handoff packets. Each job starts by rotating it, so a checkout holds at most the current and the previous job. Run the helper at the start:

```text
python <project-system>/scripts/job.py start <purpose> [--lane] [--type fix|feat|docs|...] [--force] [--dry-run]
python <project-system>/scripts/job.py status
python <project-system>/scripts/job.py end [--clean]
```

- `start` deletes `.tmp/job/previous/`, moves the last job's files there, ensures `.tmp/` is ignored, and writes the owner marker `.tmp/job/.job.json` (purpose, start time, host terminal ID, checkout, branch). Rotation at start is the standing cleanup authority; nothing has to be remembered at the end.
- A follow-up to the same job (same purpose slug, marker not ended) continues it without rotating, so a preview the user has open keeps working.
- Git placement follows the repository's lane rules. In a clean, detached configured session, `start` claims that session and creates `<type>/<slug>` through git-workflow's `task-start --no-launch`. A session already on a task branch continues it. In the primary checkout, the job stays on the current branch. It claims a free session only with `--lane`, or when another live agent holds the primary's job folder; the agent then works in the printed checkout by absolute path.
- The agent that claimed a lane lands it: commit, then run the printed `task-land` command under `git-workflow`'s landing rules, then `end`. Run from the primary, `status` and `end` find a session job whose marker names the caller's terminal. The helper itself never lands, merges or pushes.
- Ownership: a marker whose terminal is live and not the caller's is refused. A marker that is ended, older than 12 hours, or belongs to a finished terminal is rotated. A recent marker with no checkable terminal is refused unless `--force`, so run `end` when a job finishes. Terminal identity and liveness come from the terminal host (currently Herdr App's `HC_TERMINAL_ID` and `hc`, read only in `scripts/job.py`); without one, ownership falls back to age and `end`.
- A file the user has yet to inspect survives one more job in `previous/`. Move anything worth keeping out of `.tmp/` before the next start. A running `local-preview` locks its files; stop it before rotating.
- On a new standalone `start`, the helper clears idle, ignored contents under the selected checkout’s `.tmp/cache/`. The command reports what it cleared or retained. It preserves caches for same-job continuations and dry runs. Process inspection uses `psutil` from the invoking interpreter or the shared infrastructure runtime. If neither provides it, the helper reports that it retained the cache. Busy, uninspectable, tracked, linked or mounted state stays in place.
- Before rotation or `end --clean`, check the job and its `previous/` for misplaced board-task folders. The helper refuses rotation or explicit cleanup when it finds a directory named for a live or completed `t<id>` board item in either generation. Identify the owner and preserve required evidence before retrying. Use the same check for manual rotation.
- Without the helper, apply the same rotation by hand.

**Ignored, not merely untracked.** Check the actual destination with `git check-ignore -v <scratch-path>` before writing. Follow inherited instructions for ignore configuration; a `.tmp/` rule covers root and nested directories, but root-only `/.tmp/` rules do not. Do not relocate uncertain legacy scratch automatically. Language baselines are in `code-layouts.md`. For inventory and cleanup, load `disposable-state.md`.

---

## `AGENTS.md`

The scaffold generates only `AGENTS.md`. Keep instructions lean: link this skill rather than copying its workflow or layout. Use `project-instructions` for prose, legacy file retirement, and runtime discovery prerequisites.

Give agents the project's available verification commands and non-obvious guardrails. When no commands exist yet, say so rather than inventing them.

---

## Agent configuration

When a project opts into Brain activation, `.agent-system/agent-manifest.yml` is its tracked, provider-neutral source. Generated runtime adapters are managed by the activation system and ignored as appropriate. Keep the manifest outside provider directories and do not hand-edit generated adapters. A project without Brain activation needs no manifest.
