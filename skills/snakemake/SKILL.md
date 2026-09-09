---
name: snakemake
description: >
  Use when authoring, reviewing, debugging, or migrating Snakemake
  workflows. Trigger when Snakefile rules, .smk files, workflow/ trees,
  profiles, configs, rule scripts, environments, CI, ruleorder, expand,
  wildcards, or DAG dry-runs are involved. Invoke before changing workflow
  mechanics.
theme: sci-workflows
version: v0.6.0
---

# Snakemake Discipline

## Scope

Snakemake workflow discipline for rules, wildcards, profiles, configs, schemas, rule scripts, environments, CI, observability, DAG checks, and migration from ad-hoc runners.

## Non-Goals

- Use domain skills for hydrology, climate, geospatial, or stochastic validation inside workflow steps.
- Use `scientific-workflows` for fixture design and generated/artifact boundaries.
- Use `reproducible-computing` for environment locking and project handoff surfaces.
- Use `scientific-workflows` for numerical baseline manifests.
- Treat the role/skill boundary as mechanics versus delivery: workflow roles own implementation; this skill supplies Snakemake rules.

Policy skill. Load when a `Snakefile`, `*.smk`, `workflow/`, Snakemake profile, config, rule script, or runner is touched. Guidance combines local audit lessons with the Snakemake 9 stable documentation.

## Non-negotiables

- Use one canonical `workflow/Snakefile`; routine runners should not need `-s`.
- Put workflow code under `workflow/`, config under `config/`, static/retrieved inputs under `resources/`, and outputs under `results/`.
- Validate config and sample sheets with `snakemake.utils.validate`; missing required keys should fail at parse time.
- Prefer per-rule `conda:`, `container:`, or wrappers over ambient software assumptions.
- Put `log:` on every rule that runs a script or shell command; redirect stdout/stderr explicitly.
- Declare `threads:` and `resources:`; tune runtime values with profiles or `--set-*`, not project config.
- Avoid `-F` in automated runners. Use real dependencies, sentinels, `--touch`, or `--rerun-incomplete`.
- CI must run lint, formatting check, and a dry-run against the smallest test config.

## Reference router

- Layout, config, sample sheets, PEPs, helper placement, path conventions -> `references/layout-config.md`
- Rule bodies, wildcards, scripts, logs, resources, outputs, retries, checkpoints -> `references/rule-design.md`
- Environments, containers, storage, modules, wrappers, profiles, runners -> `references/deployment-runners.md`
- CI, reports, rule graphs, subgraph-boundary probes before a split, unit/integration tests, review checklist -> `references/testing-review.md`

Load only the reference needed for the task. For broad reviews or ports from ad-hoc runners, read all four.

## Official docs to check

- Best practices: https://snakemake.readthedocs.io/en/stable/snakefiles/best_practices.html
- Distribution and reproducibility: https://snakemake.readthedocs.io/en/stable/snakefiles/deployment.html
- Configuration: https://snakemake.readthedocs.io/en/stable/snakefiles/configuration.html
- Rules: https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html
- Modularization: https://snakemake.readthedocs.io/en/stable/snakefiles/modularization.html
- CLI: https://snakemake.readthedocs.io/en/stable/executing/cli.html

## When not to use

- Skip for tutorial code or scratch repos with one or two rules.
- Skip for pure CLI orchestration that does not need a DAG; use `make` or `just`.
- Skip for workflows already on Nextflow, Prefect, or Argo; their disciplines differ.

## Verification

- Run or specify `snakemake --dry-run` for changed DAG mechanics whenever feasible.
- Validate config against schema when the workflow has one.
- Check rule outputs, wildcards, `expand`, and `ruleorder` for ambiguity.
- Before splitting or extracting part of a workflow, establish the subgraph boundary from a complete dry-run job list — explicit targets, a scratch project directory, and the supposedly-unneeded inputs pointed at paths that do not exist (`references/testing-review.md` § Proving A Subgraph Boundary Before Splitting A Workflow).
- Confirm any output meant to survive a re-run is flagged `update(...)`, and verify a cache or skip-on-valid path with a forced-rerun before/after count — a dry-run cannot see it (`references/rule-design.md` § Outputs And Failure Semantics).
- Confirm per-rule environments or containers match the project convention.
- Report skipped dry-runs, unresolved missing inputs, environment gaps, and residual risk.

## Output

- State changed workflow files, dry-run/config validation result, affected rules, DAG risk, and remaining follow-up.
- Separate Snakemake mechanics from domain validation, reproducibility packaging, and regression baselines.
