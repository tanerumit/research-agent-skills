# Testing And Review

Use this when reviewing a Snakemake PR, adding CI, preparing a publishable workflow, or checking a port from ad-hoc scripts.

## CI Gates

- Run `snakemake --lint`.
- Run `snakefmt --check workflow/`.
- Run `snakemake -n --cores 1 --sdm conda --configfile <smallest-test-config>`.
- Make `workflow/Snakefile` parse cleanly against the smallest test config; no `KeyError` from missing optional keys at parse time.
- In CI logs, include `--printshellcmds` for debuggability and `--show-failed-logs` when rules write logs.

## Test Assets

- Add minimal integration data under `.tests/integration` for publishable workflows.
- Use Snakemake's unit-test generation only after a successful representative run.
- Review generated unit tests before committing them.
- Override test-specific values with `--config k=v`; do not clone production config into tests.

## Reports And Documentation

- Wire DAG and report generation into the task runner, not into OS-specific wrappers.
- Use `snakemake --rulegraph` or `--dag` for graph generation; see § Inspecting The DAG for renderer caveats.
- Use `snakemake --report` for portable reports.
- Annotate final outputs with report captions/categories where useful.
- For publishable workflows, generate and commit `images/rulegraph.svg`.
- Keep `workflow/documentation.md` current for publishable workflows.

## Inspecting The DAG

- `Job stats:` is sorted **alphabetically** and no flag re-sorts it (checked on 9.6.2). It says what will run, never what runs before what. For execution order use `--rulegraph dot` (one node per rule) or `--dag dot` (one node per job, wildcards in the label).
- Prefer the `dot` renderer over the alternatives, and prefer it silently-wrong-averse. On 9.6.x `--d3dag` drops edges — 48 against the same DAG's 73 in DOT — so a topological order computed from it is wrong rather than merely uglier; `--rulegraph mermaid-js` emits self-edges and mismatched pairs. Both fail with no error to notice.
- In a `--dag` graph, `style="rounded,dashed"` marks a job Snakemake considers up to date and will skip. That is the only per-job view of the run/skip split.
- Level a rule graph by **longest** path from a source, never shortest: a rule reachable by both a short and a long chain cannot start until the long one finishes, so a shortest-path level understates when it runs.
- Read that depth as dependency order, not as a schedule. Snakemake starts a job the moment its own inputs exist, not level by level, so independent chains overlap — one sample can be two rules ahead of another. The widest level bounds a stage's width, not peak concurrency, so treat it as a guide for `--cores` rather than a ceiling.

## Proving A Subgraph Boundary Before Splitting A Workflow

Before splitting, re-partitioning, or extracting part of a workflow, establish where the boundary actually falls by **reading a complete job list**, not by trusting a docstring, a design note, or an existing test.

- Dry-run the candidate subgraph's terminal outputs as **explicit targets**, against a scratch project directory with no prior outputs, and point every input the subgraph is claimed not to need at a path that **does not exist**. A real dependency then surfaces as a missing-input error instead of quietly resolving against a file left over from an earlier run.
- Read the whole `Job stats:` table. An existing test that asserts particular rule names are *absent* proves only what its author thought to exclude; it never enumerates what is present, so a shared or transitively-required rule can sit inside the boundary unnoticed.
- Expect the answer to be wider than the prose claims. Rules that produce shared artifacts — a region, a grid, a manifest declared identically in several workflows — are easy to omit from a written description precisely because they feel like infrastructure, and they are the ones that turn a split into a contract change.
- Check the boundary in **both** directions. A rule left behind may declare an input produced by a rule that moves out, which converts an internal edge into a cross-workflow dependency the split must then either satisfy or sever. Grep the remaining side for every output path the departing side produces.

## Review Checklist

- Is there exactly one canonical `workflow/Snakefile`?
- Are configs and sample sheets schema-validated?
- Are all script/shell rules logged, and are logs actually populated by redirection or tool flags?
- Are rule scripts under `workflow/scripts/` and helpers under `workflow/lib/`?
- Are environments per-rule and fine-grained?
- Are resources, threads, and runtime settings declared rather than hardcoded?
- Are outputs modeled as files when possible, with `directory()` only when necessary?
- Are wrappers/modules pinned?
- Are runner commands version-controlled, dry-runnable, and free of `-F`?
- Does CI lint, format-check, and dry-run the smallest test workflow?
- Does any renamed, moved, or removed output path still appear as an `input:` in another Snakefile? Dry-run every entry point, not only the one that was edited.
- For a split or extraction, was the subgraph boundary established from a complete dry-run job list rather than from prose? See § *Proving A Subgraph Boundary Before Splitting A Workflow*.

## Standalone Scripts

- Use `argparse` in scripts that are also runnable outside Snakemake.
- In dual-mode scripts, do not hardcode example paths in the `else:` branch under `if "snakemake" in globals():`.
