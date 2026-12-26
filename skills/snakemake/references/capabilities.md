# Capabilities And Where To Look

Use this when the task needs a Snakemake mechanism the other references do not cover, when a feature's minimum version matters, or when the official page for a detail is needed. Checked against Snakemake 9.27.2. All `stable/` paths below are relative to https://snakemake.readthedocs.io/en/stable/.

## Version floors

Compare against `snakemake --version` before recommending a feature or trusting a behaviour. Rows marked *behaviour* change what an unchanged workflow does.

| From | What changed |
|---|---|
| 8.0 | Executor and storage plugins replace built-in cluster and remote support; `--sdm` supersedes the deprecated `--use-conda` and `--use-singularity`; `subworkflow`, `dynamic()` and `version:` are removed |
| 8.2 | `from_queue()` for continuously arriving input |
| 8.7 | `update()` and `before_update()` output and input flags |
| 8.29.2 | `gpu`, `gpu_manufacturer` and `gpu_model` standard resources |
| 9.0 | Logger plugins (`--logger`), the one breaking change from 8; dynamic module names (`module: name: ...`) |
| 9.7 | `--omit-flags` treats flagged outputs, such as `pipe`, as plain files |
| 9.9 | *Behaviour*: `mermaid-js` graph edges fixed. Python 3.13 supported |
| 9.10 | Scheduler plugins (`--scheduler`) |
| 9.11 | *Behaviour*: a changed `run:` body triggers a rerun again. Report landing page with custom metadata |
| 9.12 | Pathvars (`<results>/...`, `pathvars:`) |
| 9.13.7 | *Behaviour*: an `update()` output is backed up and restored when its job fails |
| 9.14 | `script:` accepts Hy |
| 9.17 | *Behaviour*: `Job stats` follows topological order. Database metadata store (`--persistence-backend db`, experimental); callable `priority:`; per-test comparison commands in generated unit tests |
| 9.19 | *Behaviour*: the profile file is `profile.yaml`; `config.yaml` is still read. `--profile` and `--workflow-profile` accept a YAML file path |
| 9.20 | `subpath(..., with_suffix=)`, `as_py_module()`; between-workflow caching for named multi-output rules. *Behaviour*: a `runtime` override from the CLI or a profile is read as minutes |
| 9.21 | `prepend_param()` |
| 9.22 | `choose_file()`, `choose_folder()`, `choose_tmp()`; semantic helpers in `resources:`; `temp` default pathvar; Python 3.14 supported |

For anything not listed, search the changelog (`stable/project_info/history.html`) for the feature name. `stable/getting_started/migration.html` covers the 7 to 8 and 8 to 9 moves.

## Mechanism by need

| Need | Mechanism | Page under `stable/` |
|---|---|---|
| Many short jobs swamp a cluster queue | `group:` on rules, or `--groups` with `--group-components`; `localrules:` for trivial rules. Groups are ignored in local runs | `executing/grouping.html` |
| An expensive, data-independent step recurs across projects | Between-workflow caching: `cache: True` on the rule, `--cache`, and `SNAKEMAKE_OUTPUT_CACHE`. Not for reuse within one workflow, which Snakemake already handles | `executing/caching.html` |
| Run on SLURM, HTCondor, Kubernetes or a cloud | An executor plugin selected with `--executor` in a profile; `cluster-generic` when no plugin fits | `executing/executors.html`, plugin catalog |
| Inputs or outputs live in object storage or behind a URL | A storage plugin, as `--default-storage-provider` or a `storage:` directive; `retrieve=False` and `keep_local=True`; access patterns (`access.sequential`, `access.random`, `access.multi`) | `snakefiles/storage.html` |
| One flag should apply to every input or output | Global `inputflags:` and `outputflags:` directives, scoped per module | `snakefiles/rules.html` § Setting default flags |
| Stream between two jobs without an intermediate file | `pipe()` output; producer and consumer run simultaneously as one group | `snakefiles/rules.html` § Piped output |
| Jobs need a database, socket or ramdisk alive while they run | `service()` output | `snakefiles/rules.html` § Service rules/jobs |
| Split work into N parts and merge | The `scattergather:` directive with `scatter.<name>(...)` and `gather.<name>(...)`; the part count is adjustable with `--set-scatter` | `snakefiles/rules.html` § Defining scatter-gather processes |
| Sweep a parameter table | `Paramspace`, which maps table rows to wildcard patterns and back | `snakefiles/rules.html` § Parameter space exploration |
| Downstream jobs depend on computed content | `checkpoint`, after confirming the outputs are not knowable from config | `snakefiles/rules.html` § Data-dependent conditional execution |
| Reuse a rule with different inputs or parameters | `use rule a as b with:` | `snakefiles/rules.html` § Rule inheritance |
| Render a configuration file for a tool | `template_engine: "jinja2"` or `"yte"` | `snakefiles/rules.html` § Template rendering integration |
| Exploratory analysis as a tracked step | `notebook:` with `--draft-notebook` and `--edit-notebook` | `snakefiles/rules.html` § Jupyter notebook integration |
| The DAG is too large to resolve quickly | `--batch RULE=i/n`; `--until` and `--omit-from` to cut the DAG; the database metadata store when `.snakemake/metadata` strains the filesystem | `executing/cli.html` § Dealing with very large workflows, `executing/provenance.html` |
| See why a job reruns or what changed | The `reason:` line of each job in a dry-run; `--list-changes {code,input,params}`; `--summary`; `--rerun-triggers` to restrict the triggers | `executing/cli.html` |
| Debug DAG construction or a job | `--debug-dag`, `--print-compilation`, `--debug` for a PDB session, `--show-failed-logs`, `--keep-incomplete` to inspect a failed job's outputs | `snakefiles/debugging_workflows.html` |
| Monitor a run in an external system | A logger plugin through `--logger` | `executing/monitoring.html` |
| Freeze conda environments exactly | `<platform>.pin.txt` files generated with `snakedeploy pin-conda-envs`; refresh with `snakedeploy update-conda-envs` | `snakefiles/deployment.html` § Integrated Package Management |
| Ship conda environments as one image | `snakemake --containerize > Dockerfile`, then the `containerized:` directive | `snakefiles/deployment.html` § Containerization of Conda based workflows |
| Deliver results with their provenance | `report()` output flags with captions, categories and labels; `--report report.html` or `report.zip` | `snakefiles/reporting.html` |
| Use someone else's workflow | `module` with `github(...)` or `gitlab(...)` pinned by tag or commit, or `snakedeploy deploy-workflow` | `snakefiles/modularization.html`, `snakefiles/deployment.html` |
| Hand a step to another workflow system | `handover: True` for Nextflow and similar; `--export-cwl` | `snakefiles/foreign_wms.html`, `executing/interoperability.html` |

Core rule syntax (wildcards, input functions, flags, handlers, `ruleorder`) is in `snakefiles/rules.html`; config, schemas and PEPs in `snakefiles/configuration.html`; every CLI option and the profile rules in `executing/cli.html`; layout and publication standards in `snakefiles/best_practices.html` and `snakefiles/deployment.html`.

`script:` runs Python, R, R Markdown, Julia, Rust, Bash, Xonsh and Hy files. Each language receives the `snakemake` object in its own form; see `snakefiles/rules.html` § External scripts before writing a non-Python script.

## Outside the core docs

- Plugin catalog, with install lines, settings and resources per plugin: https://snakemake.github.io/snakemake-plugin-catalog/
- Wrappers and meta-wrappers, to check before writing a tool rule: https://snakemake-wrappers.readthedocs.io
- Workflow catalog and its inclusion rules, for publishable workflows: https://snakemake.github.io/snakemake-workflow-catalog
- Workflow template with the standard layout: https://github.com/snakemake-workflows/snakemake-workflow-template
- Snakedeploy, for deploying workflows and pinning or updating environments: https://snakedeploy.readthedocs.io
- Snakefmt: https://github.com/snakemake/snakefmt
- GitHub Action for lint and test runs: https://github.com/snakemake/snakemake-github-action
- Example cluster profiles: https://github.com/snakemake/snakemake-cluster-profiles
