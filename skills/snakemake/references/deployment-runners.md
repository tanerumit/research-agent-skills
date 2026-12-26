# Deployment And Runners

Use this when working on environments, containers, storage plugins, modules, wrappers, workflow profiles, runner commands, or ports from ad-hoc shell scripts.

## Software Deployment

- Declare per-rule `conda:` directives pointing at `workflow/envs/<purpose>.yaml`.
- Keep envs fine-grained. A mega-env carrying Python, R, Julia, and every domain library will fail to solve.
- Activate software deployment in runners with `--software-deployment-method conda` or `--sdm conda`.
- Legacy `--use-conda` still exists, but new runners should use `--sdm`.
- Use workflow-global `conda: "workflow/envs/global.yaml"` only for packages needed before rules execute, such as pandas, PEP tooling, or storage plugins.
- Prefer Pixi or isolated Conda/Mamba installs for Snakemake itself. Use pip only when explicitly needed and documented.
- Pin Snakemake and load-bearing dependencies to major.minor.
- Commit lock files such as `pixi.lock` or `conda-lock`.

## Containers, HPC, And Storage

- Declare `container:` per rule or globally when containerizing. A Dockerfile with no `container:` in any rule is parallel reality.
- Prefer `container:` plus `--sdm apptainer` for containerized runs.
- When combining containers and conda, let Snakemake enter the container first and then activate the rule env.
- If using `envmodules:` on HPC, also provide a conda env or container fallback; environment modules are site-specific.
- Use storage plugins through declared workflow/global dependencies. Do not assume a plugin exists because it is installed on one machine.
- Executors, storage providers, schedulers (9.10), loggers and report backends are separately installed plugins (for example `snakemake-executor-plugin-slurm`). Pin each one in the project environment beside Snakemake, select it in a profile (`executor:`, `default-storage-provider:`), and read its options and resources from its plugin catalog page, not from the core docs.

## Modules And Wrappers

- Use `module`/`use rule` for reusable external workflows.
- Pin GitHub/GitLab module sources by tag or commit.
- Pass explicit config sections into modules and use prefixes/rule aliases to avoid collisions.
- Use pinned wrappers or meta-wrappers when a rule recurs across workflows.
- Pin wrappers by tag or commit, not a moving branch.
- Prefer wrappers over local shell fragments when the tool invocation is common and supported.

## Runners And Profiles

- Avoid blanket `-F` in automated runners. Encode real dependencies, including meaningful sentinel outputs where needed; use targeted `--forcerun` for a deliberate rerun and `--rerun-incomplete` for incomplete jobs.
- `--touch` updates existing output timestamps without running the jobs. It is not a rerun or recovery mechanism. Use it only to accept independently checked outputs with a recorded reason, never to bypass a failed computation. See the [CLI reference](https://snakemake.readthedocs.io/en/stable/executing/cli.html).
- Wrap one `snakemake` invocation per runner recipe. Multi-stage flow belongs in `include:`, modules, and `rule all`.
- Always include `--cores`/`-c` in runnable commands.
- Use `-n`/`--dry-run` before destructive or expensive runs.
- Pair `--keep-going` with `--rerun-incomplete` on follow-up when rules write `temp()` outputs.
- Keep CLI invocations in version control: Justfile, pixi task, GitHub Actions step, or workflow profile.
- Do not rely on user-private `.cmd` files.
- Put executor, default resources, and site/runtime settings in profiles (`workflow/profiles/default/profile.yaml` or external profiles), not in the Snakefile. Name the file for the pinned release: `profile.yaml` (optionally `profile.v9+.yaml`) is read from 9.19.0; earlier releases read only `config.yaml` in the profile directory, which newer ones still accept.
- A workflow profile in `profiles/default/` beside the Snakefile or in the working directory loads without any flag. Pass `--workflow-profile none` when a run must not pick it up.
- Prefer `--directory` or profile settings for output location/runtime context.
