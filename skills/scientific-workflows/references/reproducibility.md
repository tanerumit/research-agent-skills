# Reproducibility: reruns, environments, and handoff

Load when research code, an analysis, a model run, a notebook, or a pipeline must rerun later or on another machine: turning an ad-hoc analysis into a rerunnable workflow, setting up lock files, task runners, CI, or input manifests, debugging "works on my machine" or stale outputs, or preparing a handoff, publication supplement, or model archive. `pixi-env` owns Pixi specifics; `snakemake` owns DAG mechanics; `project-system` decides where files belong.

## Contract

Someone on a clean machine should be able to answer:

1. What inputs were used?
2. What code and environment produced the outputs?
3. What command reruns the workflow?
4. Which outputs are expected?
5. How do we know the rerun is valid?

If any answer depends on memory, local shell history, or private absolute paths, the project is not yet reproducible.

## Rules

- Commit source code, configuration, small fixtures, environment specs, and workflow definitions.
- Keep large raw data, secrets, machine-local paths, caches, and generated bulk outputs out of the repository unless it explicitly stores artifacts.
- Pin load-bearing dependencies with a lock file: `pixi.lock`, `uv.lock`, `renv.lock`, `conda-lock`, or the project equivalent.
- Prefer one documented task-runner entry point: `just`, `pixi run`, `make`, `snakemake`, `Rscript`, or `python -m`.
- Keep parameters in config files, not edited inside analysis scripts.
- Make randomness explicit with seeds and record stochastic run identifiers.
- When a gate compares outputs across two revisions, record the reference fingerprint to a scratch or redirected manifest path; the committed baseline is read-only during a gate run. Never overwrite and then restore a tracked baseline across a `git checkout`: the modification can block the checkout or contaminate the compared state.

## Minimum project surface

| Need | Expected artifact |
|---|---|
| Environment | `pixi.toml`, `pyproject.toml`, `environment.yml`, `renv.lock`, or equivalent |
| Commands | `README.md`, `Justfile`, `pixi` tasks, `Makefile`, or workflow docs |
| Inputs | `data/README.md`, manifest, catalog, or source registry |
| Parameters | `config/*.yml`, `params/*.yaml`, or documented CLI flags |
| Workflow | `workflow/Snakefile`, scripts, notebooks with execution order, or task graph |
| Validation | tests, smoke test, checksums, expected output manifest, or report comparison |

## Levels

| Level | Standard |
|---|---|
| Rerunnable | Same machine can regenerate outputs from documented commands |
| Portable | Clean machine can recreate the environment and rerun with documented inputs |
| Auditable | Outputs record provenance and validation evidence |
| Archivable | Code, config, inputs, environment, and outputs are frozen for publication or handoff |

Aim for portable during active work and auditable before outputs inform decisions.

## Common mistakes

- A README lists steps that no task runner or tested command backs.
- Notebook execution order differs from top-to-bottom order.
- Environment specs exist without lock files.
- Outputs depend on data stored in undocumented local folders.
- Generated files are committed without the script or config that created them.
- Figures and tables are edited by hand after generation with no recorded patch.
- CI tests code style but never executes a workflow smoke test.

## Verification and report

- Run the documented command from a clean shell.
- Confirm a fresh environment can be solved or restored.
- Execute a tiny smoke workflow with small fixtures or a reduced config.
- Check generated outputs against expected names, schemas, dimensions, or checksums.
- Check that no committed config contains absolute local paths or secrets.

State the rerun command, the environment and lock source, the input manifest, expected outputs, and validation evidence. Report what remains machine-local, private, unpinned, untested, or manually edited, and record unresolved irreproducibility as explicit technical debt.
