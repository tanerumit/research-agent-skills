# Scaffolding — Copier mechanics

Operating the `copier copy` / `copier update` workflow for the bundled
`template/`. The placement conventions the scaffold *targets* are in `layout.md`
and the language variants — load those for "where does this file go?"; load this
file for "how do I scaffold or update a project?".

Requires Python ≥ 3.8.

---

## 0. Install Copier (once)

```bash
pip install copier jinja2-time
# or, if pixi is available globally:
pixi global install copier
```

`jinja2-time` supplies the `{% now %}` tag the template uses for the license
year. Because the template declares a Jinja extension, Copier treats it as a
trusted template — pass `--trust` on `copier copy` / `copier update` (shown
below). This is expected for a locally-authored template.

---

## 1. Choose the project type

The template prompts for `project_type` first; it drives which files render:

| `project_type` | Renders |
|---|---|
| `generic` | Instruction files, `README`, `LICENSE`, `.gitignore`, and the `dev/` workflow skeleton only — no language package structure |
| `r` | Generic **+** R package layout (`DESCRIPTION`, `R/`, `man/`, `tests/testthat/`, `vignettes/`, `inst/`, `.Rproj`, `.Rbuildignore`) |
| `python` | Generic **+** Python `src/`-layout package (`pyproject.toml`, `src/<pkg>/`, `tests/`) |
| `hybrid` | Generic **+** R **+** Python-under-`python/` **+** `pixi.toml` |

Language questions are asked only when relevant (`project_slug` and
`r_version_min` for `r`/`hybrid`; `python_package_name` and `python_version_min`
for `python`/`hybrid`).

---

## 2. Create a new project

```bash
# From the bundled template (resolve <skill-root> to this skill's directory):
copier copy --trust <skill-root>/template path/to/my-new-project

# Preview without writing files:
copier copy --trust --pretend <skill-root>/template path/to/my-new-project

# Supply answers non-interactively (CI / scripting):
copier copy --trust --defaults \
  --data project_type=python \
  --data project_name="My Tool" \
  --data author_name="Jane Smith" \
  --data author_email="jane@example.com" \
  --data description="One-sentence summary" \
  path/to/my-new-project
```

Press Enter to accept the default shown in brackets. `.jinja` suffixes are
stripped automatically. `DESCRIPTION` and `*.Rproj` are guarded by
`_skip_if_exists`, so re-running over an existing project never clobbers them.

| Prompt | Example | Asked for |
|---|---|---|
| `project_type` | `hybrid` | all |
| `project_name` | My Awesome Package | all |
| `project_slug` | MyAwesome.Package | r, hybrid |
| `python_package_name` | myawesome_package | python, hybrid |
| `author_name` / `author_email` | Jane Smith / jane@example.com | all |
| `author_orcid` | 0000-0000-0000-0000 *(optional)* | all |
| `description` | One-sentence summary | all |
| `license` | MIT / Apache-2.0 / GPL-3 / LGPL-3 | all |
| `r_version_min` | 4.1.0 | r, hybrid |
| `python_version_min` | 3.11 | python, hybrid |

---

## 3. Set up the environment

```bash
cd my-new-project

# hybrid — unified R + Python via pixi (preferred):
pixi install

# r — devtools:
Rscript -e 'install.packages("devtools")'

# python — editable install:
pip install -e ".[dev]"
```

For `hybrid`, prefer `pixi install`; the template is built around one pixi
environment covering both languages, keeping the R/Python versions consistent
with the declared minimums.

---

## 4. Day-to-day tasks (hybrid, via pixi)

```bash
pixi run check     # R CMD CHECK
pixi run test-r    # devtools::test()
pixi run docs-r    # devtools::document()
pixi run test-py   # pytest
pixi run lint      # ruff check
pixi run test      # everything
```

Reach for these before raw `Rscript` / `pytest` in a hybrid project.

---

## 5. Update a project when the template changes

Copier records the answers in `.copier-answers.yml`, so once a project is
created from a **git-ref** template, updates are a one-liner from inside it:

```bash
cd my-new-project
copier update --trust
```

Copier merges upstream changes and only re-prompts for new questions. Force the
template's version on conflict with `copier update --trust --overwrite`.

> **`copier update` needs a git-ref template.** Copier can only update a project
> whose `.copier-answers.yml` records a `_commit` — which it writes only when the
> template was consumed from a git repository (a git URL, or a template published
> as a repo root and tagged). Scaffolding from the local `<skill-root>/template`
> path records `_src_path` (a machine-specific absolute path) but no `_commit`, so
> `copier update` reports *"cannot obtain old template references"*. Use the local
> path for one-shot `copier copy`; to enable updates, distribute this template as
> its own git repository / ref and scaffold from that. Do not commit a project's
> `.copier-answers.yml` `_src_path` line as-is into a shared repo — it is not
> portable across machines.

---

## 6. Post-scaffold checklist

Copier does not automate everything. Walk these after `copier copy`:

**Git** — `git init` and commit the rendered scaffold; document the branch
strategy in `AGENTS.md` if agents should branch.

**Instructions** — refine `AGENTS.md` with `project-instructions`, retaining only
repo-specific guardrails, exact verification entry points, and triggered
references. Keep `CLAUDE.md` a thin importer. Describe the real architecture in
a maintained-current reference rather than expanding the instruction file.

**Agent activation** — review the tracked `.claude/agent-manifest.yml`, then
run `brain refresh --agent-system --project .`. The generated `.agents/`,
`.codex/`, and `.claude/` adapters are gitignored; the ignore exempts the
manifest, which is the one tracked file in `.claude/`.

**Board command surface** — activation makes the `todo-board` skill available;
it does not install a bare `todoboard` executable on `PATH`. Drive board
operations through the skill unless the project installs and documents a host
wrapper.

**Dependencies & reproducibility** — keep dependency inventories and versions
in their executable manifests; put only a non-obvious, action-changing
constraint in `AGENTS.md`. Confirm the pinned R/Python minimums agree across
`DESCRIPTION`, `pyproject.toml`, and `pixi.toml` (hybrid).

**Domain conventions** — maintain units, schemas, and terminology in
`dev/reference/`; add only the instruction and a triggered pointer to
`AGENTS.md` when an agent must know it before choosing a file or command.

**Data & assets** — set up `inst/extdata/` (R) with documented provenance and a
`data-raw/` directory (add to `.Rbuildignore`) for data-prep scripts.

**Validation run** — `pixi run check` / `test-r` / `test-py` / `lint` (hybrid),
or the language-appropriate equivalents, pass clean before calling setup done.

---

## 7. Other Copier templates

The same commands work for any Copier template — only the source changes
(`copier copy --trust gh:org/repo@v1.2 ./dest`). Prompts, layout, and post-setup
steps differ per template; consult that template's own README rather than
assuming this one's structure.

---

## Verification

- Prefer `copier copy --trust --pretend` to preview answers before writing.
- After scaffolding, confirm the rendered tree matches the selected
  `project_type` and run the post-scaffold checklist.
- Confirm `.copier-answers.yml` exists before using `copier update`.
- Report any skipped install / test / dry-run / post-scaffold step and residual
  risk. Hand generated `AGENTS.md` / `CLAUDE.md` content to `project-instructions`.
