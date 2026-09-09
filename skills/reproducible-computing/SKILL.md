---
name: reproducible-computing
description: >
  Use when research code, analyses, model runs, notebooks, pipelines,
  environments, or results must be reproducible. Trigger when reruns, lock
  files, task runners, provenance, CI, manifests, publication supplements,
  or handoff archives are involved. Invoke when hidden state could change
  outputs.
theme: sci-workflows
version: v0.2.0
---

# Reproducible Computing

## Scope

Reproducibility guidance for computational research projects: rerunnable commands, environments, input manifests, parameter files, workflow definitions, provenance, CI smoke tests, and handoff/archive surfaces.

## Non-Goals

- Use `project-system` for where files belong before deciding reproducibility artifacts.
- Use `snakemake` for detailed DAG design, rule layout, profiles, and workflow schema.
- Use `python-discipline`, `r-discipline`, or `quarto` for language-specific implementation rules.
- Use `scientific-workflows` when the main task is fingerprinting outputs to detect numerical or behavioral regressions.
- Treat the role/skill boundary as delivery versus rules: project roles own the handoff or archive; this skill supplies reproducibility checks.

Draft skill for making computational research rerunnable and inspectable. Use it with `project-system`, `python-discipline`, `r-discipline`, and `snakemake` as applicable.

## When to use

- Turning an ad-hoc analysis into a rerunnable project workflow.
- Reviewing whether results can be regenerated from source inputs.
- Setting up environments, lock files, task runners, CI, data manifests, provenance, or release artifacts.
- Debugging "works on my machine", stale outputs, hidden state, missing data, or irreproducible figures/tables.
- Preparing a project handoff, publication supplement, model archive, or decision-support evidence package.

## Core contract

Someone on a clean machine should be able to answer:

1. What inputs were used?
2. What code and environment produced the outputs?
3. What command reruns the workflow?
4. Which outputs are expected?
5. How do we know the rerun is valid?

If any answer depends on memory, local shell history, or private absolute paths, the project is not yet reproducible.

## Operating rules

- Commit source code, configuration, small fixtures, environment specs, and workflow definitions.
- Do not commit large raw data, secrets, machine-local paths, caches, or generated bulk outputs unless the repo explicitly stores artifacts.
- Pin load-bearing dependencies with a lock file: `pixi.lock`, `uv.lock`, `renv.lock`, `conda-lock`, or project equivalent.
- Prefer one documented task runner entry point: `just`, `pixi run`, `make`, `snakemake`, `Rscript`, or `python -m`.
- Keep parameters in config files, not edited directly inside analysis scripts.
- Make randomness explicit with seeds and record stochastic run identifiers.
- Store provenance next to outputs: command, git commit, config, environment, input manifest, and timestamp.
- When a gate compares outputs across two revisions (A/B baseline check), record the reference fingerprint to a **scratch/redirected** manifest path — the committed baseline is read-only during a gate run. Never overwrite-then-restore a tracked baseline artifact across a `git checkout`: the modification can block the checkout or contaminate the compared state.

## Minimum project surface

| Need | Expected artifact |
|---|---|
| Environment | `pixi.toml`, `pyproject.toml`, `environment.yml`, `renv.lock`, or equivalent |
| Commands | `README.md`, `Justfile`, `pixi` tasks, `Makefile`, or workflow docs |
| Inputs | `data/README.md`, manifest, catalog, or source registry |
| Parameters | `config/*.yml`, `params/*.yaml`, or documented CLI flags |
| Workflow | `workflow/Snakefile`, scripts, notebooks with execution order, or task graph |
| Validation | tests, smoke test, checksums, expected output manifest, or report comparison |

## Reproducibility levels

| Level | Standard |
|---|---|
| Rerunnable | Same machine can regenerate outputs from documented commands |
| Portable | Clean machine can recreate environment and rerun with documented inputs |
| Auditable | Outputs record provenance and validation evidence |
| Archivable | Code, config, inputs, environment, and outputs are frozen for publication or handoff |

Aim for portable during active work and auditable before using outputs for decisions.

## Common mistakes

- A README lists steps that are not backed by a task runner or tested command.
- Notebook execution order differs from top-to-bottom order.
- Environment specs exist without lock files.
- Outputs depend on data stored in undocumented local folders.
- Generated files are committed without the script/config that created them.
- Figures and tables are manually edited after generation with no recorded patch.
- CI tests code style but never executes a workflow smoke test.

## Verification

- Run the documented command from a clean shell.
- Confirm a fresh environment can be solved or restored.
- Execute a tiny smoke workflow using small fixtures or a reduced config.
- Verify generated outputs match expected names, schemas, dimensions, or checksums.
- Check that no committed config contains absolute local paths or secrets.
- Record unresolved irreproducibility as explicit technical debt.

## Output

- State the rerun command, environment/lock source, input manifest, expected outputs, and validation evidence.
- Report what remains machine-local, private, unpinned, untested, or manually edited, including residual risk.
- Hand off output fingerprint design to `scientific-workflows` and detailed DAG work to `snakemake`.

## References

- `references/reproducibility-surface.md` for the expected artifact surface, reproducibility levels, and common mistakes.
- `project-system` for where files belong in `workspace/<project>/`.
- `snakemake` for DAG-based scientific workflows.
- `python-discipline` and `r-discipline` for language-specific implementation validation.
- `quarto` for reproducible reports.
