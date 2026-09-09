# Reproducibility Surface

## Minimum Project Surface

| Need | Expected artifact |
|---|---|
| Environment | `pixi.toml`, `pyproject.toml`, `environment.yml`, `renv.lock`, or equivalent |
| Commands | `README.md`, `Justfile`, `pixi` tasks, `Makefile`, or workflow docs |
| Inputs | `data/README.md`, manifest, catalog, or source registry |
| Parameters | `config/*.yml`, `params/*.yaml`, or documented CLI flags |
| Workflow | `workflow/Snakefile`, scripts, notebooks with execution order, or task graph |
| Validation | tests, smoke test, checksums, expected output manifest, or report comparison |

## Reproducibility Levels

| Level | Standard |
|---|---|
| Rerunnable | Same machine can regenerate outputs from documented commands |
| Portable | Clean machine can recreate environment and rerun with documented inputs |
| Auditable | Outputs record provenance and validation evidence |
| Archivable | Code, config, inputs, environment, and outputs are frozen for publication or handoff |

Aim for portable during active work and auditable before using outputs for decisions.

## Common Mistakes

- A README lists steps that are not backed by a task runner or tested command.
- Notebook execution order differs from top-to-bottom order.
- Environment specs exist without lock files.
- Outputs depend on data stored in undocumented local folders.
- Generated files are committed without the script/config that created them.
- Figures and tables are manually edited after generation with no recorded patch.
- CI tests code style but never executes a workflow smoke test.
