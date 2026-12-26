# Layout And Configuration

Use this when creating or reviewing workflow structure, `workflow/Snakefile`, `workflow/rules/*.smk`, `config/`, sample sheets, PEPs, helper code, and path conventions.

## Layout

- Use one canonical `workflow/Snakefile` per project; Snakemake auto-detects it from the repo root.
- Put local stages in `workflow/rules/<stage>.smk` and `include:` them from the canonical Snakefile.
- Use includes for local rule files that share one config; use modules for external or reusable workflows.
- Refactor multi-Snakefile repos named `Snakefile_*` driven by `.cmd`/`.sh` runners. Orchestration is Snakemake's job.
- Keep workflow helpers in `workflow/lib/<name>.py`, imported rather than copy-pasted.
- Place rule-called scripts under `workflow/scripts/` mirroring the calling rule, such as `<stage>/<verb>.py` or `.R`.
- Use the canonical top-level layout: `config/`, `resources/` for retrieved/static inputs, `results/` for outputs, and `workflow/`.
- Inside `workflow/`, prefer `rules/`, `envs/`, `scripts/`, `notebooks/`, `report/`, `schemas/`, optional `profiles/default/`, and `Snakefile`.
- Avoid `__init__.py` at repo root unless `pyproject.toml` is present. Do not half-package.
- Add `from snakemake.utils import min_version; min_version("<major.minor>")` when using version-sensitive features.

## Config

- Read `config["key"]` directly. Never re-parse `sys.argv` for `--configfile`.
- Load config with `configfile: "config/config.yaml"` from the canonical Snakefile.
- Remember that `configfile:` paths are interpreted relative to the invocation working directory.
- Snakemake merges `configfile:`, `--configfile`, and `--config` into the global `config` dict; command-line keys win.
- Ship `workflow/schemas/config.schema.yaml` and validate immediately after parsing: `validate(config, "schemas/config.schema.yaml")`. A relative schema path resolves against the directory of the Snakefile that calls `validate`, not the working directory, so `"config/schema.yaml"` called from `workflow/Snakefile` looks for `workflow/config/schema.yaml`.
- Use JSON Schema defaults deliberately; missing required keys should fail at parse time.
- Validate tabular sample sheets too: load with pandas or Polars, then `validate(samples, "schemas/samples.schema.yaml")`; the schema describes one row.
- Use PEPs only for portable sample/project metadata. Keep workflow-specific knobs in ordinary config.
- Keep one config per project. Avoid `*_linux.yml`/`*_windows.yml`; OS-specific paths derive from one root variable or CLI/profile settings.
- Override specific keys via `--config k=v` for tests; do not duplicate production config under `tests/`.
- Declare required secrets via `envvars:` and pass them explicitly through `params:`. Do not put tokens in config files.
- Do not set `workdir:` in ordinary workflows; prefer the CLI working directory so the workflow stays portable.

## Paths

- Keep output paths readable. Do not build every path from a central `outdir` string.
- When an output root must be relocatable, or a workflow is reused as a module under another prefix, use pathvars (from 9.12): write `"<results>/{sample}.csv"` and override `results` through a `pathvars:` directive (global, per module or per rule) or the `pathvars` config key. The defaults `results`, `resources`, `logs`, `benchmarks`, `reports`, `stats` and `temp` (9.22) resolve to their own names. On an older pin, keep literal paths and relocate with `--directory`.
- Use `workflow.source_path(...)` for auxiliary source files that live beside a Snakefile, especially in imported modules.
- Use `workflow.source_path(...)` in `input:`, not `params:`, to avoid spurious reruns.
