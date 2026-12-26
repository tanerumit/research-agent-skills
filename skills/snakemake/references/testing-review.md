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
- Use Snakemake's unit-test generation (`snakemake --generate-unit-tests`, which writes pytest cases under `.tests/unit`) only after a successful representative run. Generated tests compare outputs byte by byte; for outputs that legitimately differ between runs, set a comparison command in `common.py` or, from 9.17, per test.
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

- `Job stats:` counts jobs per rule; it is not a schedule. Before 9.17.0 it is sorted **alphabetically** and no flag re-sorts it (checked on 9.6.2); from 9.17.0 its rows follow topological levels, alphabetical within a level. For execution order on any release use `--rulegraph dot` (one node per rule) or `--dag dot` (one node per job, wildcards in the label).
- Prefer the `dot` renderer; the alternatives can be wrong without raising an error. `--d3dag` emits only the edges whose upstream job still needs to run (9.27.2 source), so once any outputs exist it under-reports — 48 edges against DOT's 73 for one DAG on 9.6.x — and a topological order computed from it is wrong. `--rulegraph mermaid-js` emitted self-edges and mismatched pairs on 9.6.x; 9.9.0 fixed its edges.
- In a `--dag` graph, `style="rounded,dashed"` marks a job Snakemake considers up to date and will skip. That is the only per-job view of the run/skip split.
- Level a rule graph by **longest** path from a source, never shortest: a rule reachable by both a short and a long chain cannot start until the long one finishes, so a shortest-path level understates when it runs.
- Read that depth as dependency order, not as a schedule. Snakemake starts a job the moment its own inputs exist, not level by level, so independent chains overlap — one sample can be two rules ahead of another. The widest level bounds a stage's width, not peak concurrency, so treat it as a guide for `--cores` rather than a ceiling.

## Proving A Subgraph Boundary Before Splitting A Workflow

Before splitting or extracting a workflow, identify the producers and consumers on both sides of the proposed boundary.

- Dry-run the candidate subgraph's terminal outputs as **explicit targets**, against a scratch project directory with no prior outputs, and point every input the subgraph is claimed not to need at a path that **does not exist**. A real dependency then surfaces as a missing-input error instead of quietly resolving against a file left over from an earlier run.
- Read the full dry-run job list for the explicit targets. If a checkpoint determines downstream inputs, the initial dry-run can omit jobs until the checkpoint executes. In a separate scratch directory for each relevant outcome, run the checkpoint on a small fixture that produces that outcome, then dry-run the original terminal targets and inspect the expanded DAG. Repeat for any newly revealed checkpoint. Record which branches remain unverified.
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
- For an output rename, have you checked consumers across the entry points and included files identified in `SKILL.md` § Verification?
- For a split, does the boundary account for dependencies in both directions and for branches revealed by checkpoints? See § Proving A Subgraph Boundary Before Splitting A Workflow.

## Standalone Scripts

- Use `argparse` in scripts that are also runnable outside Snakemake.
- In dual-mode scripts, do not hardcode example paths in the `else:` branch under `if "snakemake" in globals():`.
