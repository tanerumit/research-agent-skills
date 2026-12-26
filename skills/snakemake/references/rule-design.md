# Rule Design

Use this when authoring or reviewing rules, wildcards, inputs, outputs, scripts, logs, resources, retries, checkpoints, and output flags.

## Wildcards And Inputs

- Use a plain string for a wildcard path such as `"results/{sample}.csv"`. When Python supplies the prefix, double the wildcard braces to preserve them in the result, as in `f"{root}/{{sample}}.csv"`.
- Never concatenate path fragments with `+`.
- Build input lists with `expand(...)`, named parameters, `lookup()`, `branch()`, `collect()`, `multiext()`, or `subpath()` when they make intent clearer.
- Do not reimplement Snakemake semantic helpers. Before writing a lambda or helper function, check the list: `evaluate()` for a Python expression over wildcards, `exists()` for a storage-aware existence test, `parse_input()` and `extract_checksum()` to read a value from an input file, `flatten()`, and, on newer releases, `subpath(..., with_suffix=)` and `as_py_module()` (9.20), `prepend_param()` to put a flag before each file (9.21), and `choose_file()`, `choose_folder()`, `choose_tmp()` to pick the first usable path at run time (9.22). From 9.22 all helpers also work in `resources:`.
- Avoid module-scope `np.arange` path generation unless dimensions are true workflow-global constants.
- Reserve `ancient(input)` for pinned vendor data. Do not use it to silence rerun loops.
- Before moving an output, use the entry-point inventory in `SKILL.md` § Verification to find consumers, including inputs wrapped in `ancient(...)`. Coordinate the migration so the producer supplies the new path before the consumer runs. A missing input fails during DAG construction, before lifecycle handlers can record it (observed on 9.6.2).
- Keep wildcard names short and consistent: `{model}`, `{scenario}`, `{horizon}`, `{rlz}`, `{sample}`.
- Build the lookup from sanitized wildcard key to original identifier or tuple at parse time. Before inserting a key, check whether it already maps to a different original. If so, fail with the key and both originals (for example, `a/b` and `a_b` both map to `a_b`). Constrain the wildcard to the accepted keys and recover each original from the lookup.

## Rule Bodies

- Use `script:` for Python, R, Bash, and other substantial scripts. Use `shell:` only for short pure CLI calls.
- Treat the `script:` target as code, not data; never list it under `input:`.
- Write Python `script:` targets without module-level `from __future__ import ...` statements. Snakemake prepends generated wrapper code before compiling the target, so the import is no longer at the beginning of the compilation unit and raises `SyntaxError` (still so in the 9.27.2 source). Use syntax supported by the workflow's Python runtime, or invoke a future-dependent module as an external command instead.
- Avoid large `run:` blocks. `conda:` only affects shell calls inside `run:`, not Python code executing in Snakemake's own process.
- Split rules instead of branching one rule body on a parameter that names the stage.
- Collect `rule all` inputs via named keys, even when there is only one.
- Mark explicit target collectors with `default_target: True` when rule order is not enough.

### Bind script paths in loop-defined rules

When a loop declares rules that run different scripts, bind the path under `params:` and use `"{params.script_path}"` in `script:`. Reading the loop variable directly in `script:` can make every job use the path from the final iteration.

```python
SCRIPTS = {"daily": "scripts/daily.py", "monthly": "scripts/monthly.py"}

for period, script_path in SCRIPTS.items():
    rule:
        name: f"summarize_{period}"
        output: f"results/{period}.txt"
        params: script_path=script_path
        script: "{params.script_path}"
```

Smoke-run two explicit targets that require different scripts and check their outputs for a script-specific value. In this example, have each script write its own period and verify that `results/daily.txt` contains `daily` and `results/monthly.txt` contains `monthly`. A dry-run checks the DAG without executing the scripts.

## Logs And Observability

- Add `log:` to every rule running a script or shell command.
- Give the log, output, and any benchmark path the same wildcard names. For rule `summarize` with output `"results/{sample}.csv"`, use `log: "logs/summarize/{sample}.log"`. Named logs can separate streams.
- `log:` does not redirect output by itself. Wire tool log flags or shell redirection explicitly, e.g. `> {log.stdout} 2> {log.stderr}`.
- Add `benchmark:` on long-running rules and fan-out rules.
- Add `message:` on long, expensive, or non-obvious rules so scheduler logs are readable.

## Threads And Resources

- Declare CPU use with `threads:` and read it as `{threads}` inside `shell:`.
- Treat `threads:` as a maximum; Snakemake may scale it down based on available `--cores`.
- Declare total per-job memory with `resources: mem_mb=...`.
- Use the standard resource names, which executors interpret, never synonyms such as `time` or `tmp`: `mem` and `disk` as strings with a unit (`"4GB"`) or `mem_mb` and `disk_mb` as integers; `runtime` as integer minutes or a string such as `"2h"`; `tmpdir`; and `gpu`, `gpu_manufacturer`, `gpu_model`.
- Use dynamic resources when cost scales with input, threads, or retry attempt, e.g. `mem_mb=lambda wc, input, attempt: max(2 * input.size_mb * attempt, 1000)`.
- Use `--set-threads`, `--set-resources`, and profiles for runtime tuning. Do not encode machine-specific resources in project config.

## Outputs And Failure Semantics

- Use `directory()` only for true directory outputs. Prefer file outputs when possible.
- Never let multiple rules write into the same `directory()` output.
- Use `temp()` for disposable intermediates and `protected()` for expensive final products.
- Use `ensure(..., non_empty=True)` or checksums for outputs that must be validated before a job counts as successful.
- Flag an output revalidated in place with `update(...)` to preserve it during pre-job preparation. Retention after a failed job depends on the release: before 9.13.7 failed-job cleanup deletes the file (observed on 9.6.2); from 9.13.7 Snakemake backs the file up and restores the previous version when the job fails. Do not rely on the restore unless the pinned release has it and a refusal test has shown it. If a refusal must preserve an existing publication, validate it before scheduling its producing job, including in input callbacks after a missing checkpoint plan is rebuilt. Do not claim rollback or protection against mutation after validation.
- Before 9.13.7, protect an expensive `update(...)` output that a failed job would delete. At job start, hard-link its files into a sibling folder that no rule declares. Write the replacement to a temporary file and move it into place: a hard link shares its data with the original, so an in-place write or append changes the kept copy too. On the next run, restore them when the output is missing or incomplete and the kept copy is complete. Remove the links once the new output is written and validated. Put this in an imported module, because an edit to a `script:` file triggers reruns, and log a warning when links are unavailable, as on another volume or FAT.
- Exercise successful forced reuse and deliberate refusal with existing outputs, including a missing rebuildable plan when applicable. Compare file presence and bytes before and after each invocation; a dry-run cannot establish retention. Snakemake may refresh timestamps without changing bytes, so an mtime change alone does not prove a content rewrite.
- Use `retries:` for platform-independent flaky steps such as downloads.
- Use CLI `--retries` for unreliable cluster/cloud execution.
- Use `shadow:` for tools that spill many side files, and document cleanup with `--cleanup-shadow`.
- When a rule reads the pre-update state of a file that another rule updates, mark that input `before_update(...)` so Snakemake takes the file as it is on disk instead of scheduling its producer; this also breaks the cycle.
- Use `checkpoint` only when downstream outputs are genuinely unknown until runtime. If outputs are knowable from config or sample sheets, model them statically.
