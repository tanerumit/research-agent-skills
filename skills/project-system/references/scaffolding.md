# Scaffolding with Copier

Load for project creation or a template update. The bundled `template/` supports `project_type: analysis | python-package | r-package`. Preview the rendered paths before writing; inspect every collision, including hidden files. The project may use an established coherent layout instead.

## Choose only needed integrations

- `brain_activation: false` by default. Set true only when this project will consume Brain's agent artifacts. Then render the tracked `.agent-system/agent-manifest.yml`; after rendering, use Brain's project-specific activation and status commands only if the CLI is installed and the target roots are valid. Without that opt-in, no manifest, activation, or Brain CLI step is required. When adding a role to the manifest, do not also list its bound skills: activation routes them per role, and `brain status --agent-system` flags a route that does not resolve. List a skill explicitly only when the root agent must invoke it outside the role.
- `board_view: none` by default. Choose `markdown` for a plain board view or `obsidian` for the Obsidian view only when project work needs a board. A board scaffold ships an empty `dev/tasks/` and states `trunk: main` and `worktree_policy: concurrent`, which adoption requires, with no ledger or static view; the rendered `dev/README.md` gives the first-run adoption sequence, and the chosen view selects `render` or `render --base` there. `todo-board` owns adoption, operations, views, and closure. With `brain_activation` too, the scaffold ships `dev/scripts/todo.py` (plus a `pixi run todo` task where `pixi.toml` exists), which runs the activated skill's CLI and names the refresh command when it is missing.
- `analysis` is the default non-package workspace. Select R, Python, both (the default), or neither through `analysis_languages`; no languages means no Pixi environment. Source, data, notebook, report and deliverable folders are documented homes created on demand. `python-package` uses `src/<package>/`; `r-package` uses the R layout, with `with_python: true` adding the parallel `python/` package and Pixi environment. Use `layout.md` for shared placement and the applicable section of `code-layouts.md` for source and package paths. Old answers remain valid while saved `.copier-answers.yml` files use them: `generic` maps to analysis without languages, `scripts` to analysis with R/Python, `python` to python-package, and `r`/`hybrid` to r-package without/with Python. New projects use the three canonical names. Retire an alias only after confirming no workspace project's saved answers still use it; do not migrate existing projects merely for naming.

Create every new project by rendering this template, not by hand-assembling its files: the render supplies the tracked `.copier-answers.yml`, `.git-workflow.yml`, `.agent-env.yml`, `.gitattributes`, secret and projection ignores, package build exclusions, and the activation bootstrap section in `dev/README.md`. Adapt the rendered files afterwards as needed.

Root setup defaults are portable: Git uses `mode: branch` with automatic pushing disabled; attributes normalize text to LF, with CRLF for `.bat` and `.cmd`. The launcher selector uses Pixi's default environment for selected analysis languages and R packages with Python, system R for R-only packages, `.venv` for Python packages, and `inherit` for analysis without languages. Track `pixi.lock` whenever Pixi is used. Create the selected environment before launching; change the selector when the project's runtime differs. These files do not require Brain activation. Keep authored `docs/` visible to Git; only R packages ignore it as generated pkgdown output.

## Preview and apply

Use an environment with `copier` and `jinja2-time` installed; the Brain environment declares both. Resolve the bundled template path from this skill directory. For the locally authored template, inspect its extension and preview with the current Copier CLI before a trusted copy:

```powershell
copier copy --trust --pretend <skill-root>/template <destination>
copier copy --trust <skill-root>/template <destination>
```

The bundled template uses the `jinja2-time` extension. `--trust` applies to this inspected local template; do not carry it to an unrelated third-party source without reviewing that template's code and dependency needs. Compare the preview and existing files before applying. `_skip_if_exists` guards selected files, not every possible collision. Preserve existing contents unless the user has authorized the concrete overwrite.

For `copier update`, inspect `.copier-answers.yml` and the template source. A local path without a recorded template commit may not support an update; use a reviewable fresh render/diff in that case. Do not commit a machine-specific absolute `_src_path` into shared metadata.

## Verify the rendered project

Inspect visible and hidden paths, confirm only selected integrations were rendered, and run the project's narrow documented checks. Use `project-instructions` to refine `AGENTS.md` and verify runtime discovery. The scaffold no longer generates a `CLAUDE.md` importer; remove obsolete `claude_instructions` answers during template migration and reconcile any existing importer through `project-instructions`. Put documented project commands in `README.md`'s Development section; for a generic project with no commands yet, say so clearly instead of inventing checks. Follow `git-workflow` for repository setup or commit. If Brain activation was selected and is available, verify the project-specific projection; otherwise report it as an optional unperformed step, not a setup failure. A board command is available only if installed or exposed by the host; activation alone does not guarantee a `todoboard` executable on `PATH`. Use the scaffolded `dev/scripts/todo.py` wrapper when present.

## Readiness check

Finish every new setup with the `repo-readiness.md` inspection against the rendered repository and its intended workload and runtimes. Setup authorizes scoped, reversible repairs of what it finds. In a fresh repository many areas reduce to quick confirmations: instruction discovery, selected activation, Git hooks path and local excludes, the remote question, effective ignore probes, and the documented checks. Always confirm:

- `.copier-answers.yml` is rendered and tracked, without an absolute `_src_path`.
- `git check-ignore` matches `.env`, `.env.local`, and `.Renviron` while `.env.example` stays visible; package builds exclude them too.
- With activation, `dev/README.md` links canonical machine setup and lists the root, shim, and hook prerequisites. Activate from a fresh shell, not the setup session.
- Hook event coverage, such as whether a guard's matcher receives this runtime's shell events, is verified with harmless fixtures or recorded `?` with the infrastructure runtime-configuration owner. Do not edit canonical hook registration from a project setup.

Record each area that does not apply and why; do not add optional features to fill one. Report the verdict (**ready**, **ready with limits**, **blocked**, or **not yet verified**) with the setup outcome and the path of the live checklist it writes.
