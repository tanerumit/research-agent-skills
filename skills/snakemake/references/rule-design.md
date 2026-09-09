# Rule Design

Use this when authoring or reviewing rules, wildcards, inputs, outputs, scripts, logs, resources, retries, checkpoints, and output flags.

## Wildcards And Inputs

- Use one f-string per path. Escape literal braces with `{{}}`; leave Snakemake wildcards as `{sample}`.
- Never concatenate path fragments with `+`.
- Build input lists with `expand(...)`, named parameters, `lookup()`, `branch()`, `collect()`, `multiext()`, or `subpath()` when they make intent clearer.
- Do not reimplement Snakemake semantic helpers.
- Avoid module-scope `np.arange` path generation unless dimensions are true workflow-global constants.
- Reserve `ancient(input)` for pinned vendor data. Do not use it to silence rerun loops.
- Before renaming or removing any path under a workflow's output tree, grep every Snakefile in the project for that path as an `input:`. In a multi-entry-point project one workflow's output is routinely another's declared input — often wrapped in `ancient(...)` — and the producing rule's own file carries no sign that the path is a cross-workflow contract. Treat a path that another entry point declares as a contract surface: rename it only with a migration that re-runs the producer first. A bare rename fails the consumer with `MissingInputException` at DAG build, which is raised **before** the workflow's `onstart` / `onsuccess` / `onerror` handlers are reachable (measured on 9.6.2), so a lifecycle-based journal, notifier, or run ledger records the failure nowhere. Dry-running every entry point (`--dry-run` once per Snakefile) is what surfaces this class before a real run does.
- Keep wildcard names short and consistent: `{model}`, `{scenario}`, `{horizon}`, `{rlz}`, `{sample}`.
- Recover a sanitized wildcard value through a **parse-time key → tuple lookup**, never by parsing the wildcard string back. Sanitizing `/` to `_` is irreversible whenever the identifiers legitimately contain `_` and `-`, and the round-trip fails on exactly the members a small fixture lacks. Anchor `wildcard_constraints` to the keys actually built so the wildcard cannot match a lookalike path.

## Rule Bodies

- Use `script:` for Python, R, Bash, and other substantial scripts. Use `shell:` only for short pure CLI calls.
- Treat the `script:` target as code, not data; never list it under `input:`.
- Write Python `script:` targets without module-level `from __future__ import ...` statements. Snakemake prepends generated wrapper code before compiling the target, so the import is no longer at the beginning of the compilation unit and raises `SyntaxError`. Use syntax supported by the workflow's Python runtime, or invoke a future-dependent module as an external command instead.
- Avoid large `run:` blocks. `conda:` only affects shell calls inside `run:`, not Python code executing in Snakemake's own process.
- Split rules instead of branching one rule body on a parameter that names the stage.
- Collect `rule all` inputs via named keys, even when there is only one.
- Mark explicit target collectors with `default_target: True` when rule order is not enough.

## Logs And Observability

- Add `log:` to every rule running a script or shell command.
- Use stable paths such as `logs/{rule}/{wildcards}.log`, or named logs when separating streams.
- `log:` does not redirect output by itself. Wire tool log flags or shell redirection explicitly, e.g. `> {log.stdout} 2> {log.stderr}`.
- Add `benchmark:` on long-running rules and fan-out rules.
- Add `message:` on long, expensive, or non-obvious rules so scheduler logs are readable.

## Threads And Resources

- Declare CPU use with `threads:` and read it as `{threads}` inside `shell:`.
- Treat `threads:` as a maximum; Snakemake may scale it down based on available `--cores`.
- Declare total per-job memory with `resources: mem_mb=...`.
- Prefer standard resource names: `mem_mb`, `disk_mb`, `runtime`, `tmpdir`, `gpu`.
- Use dynamic resources when cost scales with input, threads, or retry attempt, e.g. `mem_mb=lambda wc, input, attempt: max(2 * input.size_mb * attempt, 1000)`.
- Use `--set-threads`, `--set-resources`, and profiles for runtime tuning. Do not encode machine-specific resources in project config.

## Outputs And Failure Semantics

- Use `directory()` only for true directory outputs. Prefer file outputs when possible.
- Never let multiple rules write into the same `directory()` output.
- Use `temp()` for disposable intermediates and `protected()` for expensive final products.
- Use `ensure(..., non_empty=True)` or checksums for outputs that must be validated before a job counts as successful.
- Flag a persistent or self-validating output with `update(...)`. Snakemake removes existing outputs in `Job.prepare()` before every job, so a "revalidate the existing output and skip" pattern silently never fires without it: the scheduled job deletes the very file its own revalidation was going to inspect. The failure mode is a cache that never hits rather than an error, so no unit test and no dry-run catches it — only a forced-rerun before/after measurement of cache hits does.
- Use `retries:` for platform-independent flaky steps such as downloads.
- Use CLI `--retries` for unreliable cluster/cloud execution.
- Use `shadow:` for tools that spill many side files, and document cleanup with `--cleanup-shadow`.
- Use `checkpoint` only when downstream outputs are genuinely unknown until runtime. If outputs are knowable from config or sample sheets, model them statically.
