---
name: snakemake
description: >
  Use when authoring, reviewing, debugging or migrating Snakemake workflows.
  Trigger when Snakefile rules, .smk files, workflow/ trees, profiles, configs,
  rule scripts, environments, CI, ruleorder, expand, wildcards, or DAG dry-runs
  appear. Invoke when about to change workflow mechanics.
theme: workflows
version: v0.8.0
---

# Snakemake Discipline

## Scope

Snakemake workflow discipline for rules, wildcards, profiles, configs, schemas, rule scripts, environments, CI, observability, DAG checks, and migration from ad-hoc runners.

## Non-Goals

- Use domain skills for hydrology, climate, geospatial, or stochastic validation inside workflow steps.
- Use `scientific-workflows` for fixture design, generated/artifact boundaries, environment locking, project handoff surfaces, and numerical baseline manifests.

Run `snakemake --version` before relying on version-dependent behaviour. The stable documentation describes the newest release, and a lock file can sit many minors behind it; behaviour has changed within 9.x (rerun triggers, `update()` failure handling, profile file names, `Job stats` ordering). Guidance here was checked against 9.27.2; a note that names a version holds for that version only. `references/capabilities.md` lists the version floors.

## Non-negotiables

- Use one canonical `workflow/Snakefile`; routine runners should not need `-s`.
- Put workflow code under `workflow/`, config under `config/`, static/retrieved inputs under `resources/`, and outputs under `results/`.
- Validate config and sample sheets with `snakemake.utils.validate`; missing required keys should fail at parse time.
- Prefer per-rule `conda:`, `container:`, or wrappers over ambient software assumptions.
- Put `log:` on every rule that runs a script or shell command; redirect stdout/stderr explicitly.
- Declare `threads:` and `resources:`; tune runtime values with profiles or `--set-*`, not project config.
- Avoid blanket `-F` in automated runners. Use real dependencies or targeted `--forcerun`; use `--rerun-incomplete` for incomplete jobs. `--touch` marks existing outputs current without executing jobs; reserve it for deliberate acceptance of independently verified outputs, with the rationale recorded.
- CI must run lint, formatting check, and a dry-run against the smallest test config.

## References

- Layout, config, sample sheets, PEPs, helper placement, path conventions -> `references/layout-config.md`
- Rule bodies, wildcards, scripts, logs, resources, outputs, retries, checkpoints -> `references/rule-design.md`
- Environments, containers, storage, modules, wrappers, profiles, runners -> `references/deployment-runners.md`
- CI, reports, rule graphs, subgraph-boundary probes before a split, unit/integration tests, review checklist -> `references/testing-review.md`
- Choosing a mechanism the references above do not cover (grouping, caching, plugins, pipes, services, scatter-gather, parameter spaces, storage), checking the version a feature needs, or finding the official page for a detail -> `references/capabilities.md`

Load only the reference needed for the task. For broad reviews or ports from ad-hoc runners, read the first four.

## Official docs to check

- Stable documentation, for syntax and options: https://snakemake.readthedocs.io/en/stable/
- Changelog, for when a behaviour changed: https://snakemake.readthedocs.io/en/stable/project_info/history.html
- Plugin catalog, for executor, storage, scheduler, logger and report plugins and their options: https://snakemake.github.io/snakemake-plugin-catalog/

`references/capabilities.md` maps each topic to its page. Check a flag against the installed release with `snakemake --help`; when the docs and observed behaviour disagree, the installed package's source decides.

## When not to use

- Skip for tutorial code or scratch repos with one or two rules.
- Skip for pure CLI orchestration that does not need a DAG; use `make` or `just`.
- Skip for workflows already on Nextflow, Prefect, or Argo; their disciplines differ.

## Verification

- Run or specify `snakemake --dry-run` for changed DAG mechanics whenever feasible.
- Validate config against schema when the workflow has one.
- Check rule outputs, wildcards, `expand`, and `ruleorder` for ambiguity.
- Before splitting a workflow, map the dependencies of its terminal targets in scratch. If checkpoints determine downstream jobs, inspect the expanded DAG for each relevant outcome (`references/testing-review.md` § Proving A Subgraph Boundary Before Splitting A Workflow).
- Verify retained outputs survive both successful forced reuse and deliberate refusal by comparing presence and bytes; `update(...)` prevents pre-job deletion, and restores the previous file after a failed job only from 9.13.7 (`references/rule-design.md` § Outputs And Failure Semantics).
- For a rename or refactor, inventory the default Snakefile and every entry point selected by project runners, profiles, or CI, including `-s`/`--snakefile` paths such as `Snakefile_*`. Follow their includes and local modules, search those files for the old name, and dry-run each affected entry point with its usual targets and config.
- Before claiming a rule rename or comment edit forces no reruns, know what the triggers see: the `code` trigger compares the `shell:` command text and, from 9.11.0, the source of a `run:` body (9.6.2 ignored `run:` bodies); `script:` and notebook files are compared by mtime. `snakemake --list-changes code` lists the outputs whose recorded code differs. Dry-run the same config on the base branch too; staleness the tree already has masks what the branch adds.
- Confirm per-rule environments or containers match the project convention.
- Report skipped dry-runs, unresolved missing inputs, environment gaps, and residual risk.

## Output

- State changed workflow files, dry-run/config validation result, affected rules, DAG risk, and remaining follow-up.
- Separate Snakemake mechanics from domain validation, reproducibility packaging, and regression baselines.
