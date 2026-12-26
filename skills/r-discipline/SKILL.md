---
name: r-discipline
description: >
  Use when working on R code and R packages: writing or changing functions,
  reviewing an R diff, or fixing a failing R CMD check. Trigger when testthat,
  devtools, roxygen2, NAMESPACE, S3 methods, pkgdown, NEWS entries, lintr, or the air
  formatter appear, vectorised numerics misbehave, or a package vignette under
  vignettes/ is created, converted, or rebuilt. Invoke when an R diff
  needs correctness and simplicity review. Not for vignette narrative
  (software-documentation).
theme: software
version: v0.8.0
---

# R Discipline

## Scope

Cross-project R coding discipline for implementation, review, package checks, tests, roxygen2 docs, namespace hygiene, S3 methods, numerical care, performance, and validation. Apply it after repo instructions and local style.

## Non-Goals

- Use `project-system` for repository layout, scaffolding, and substantial dependent implementation or resume.
- Use `software-documentation` for vignette narrative and `quarto` for `.qmd` syntax. This skill keeps vignette packaging: format, engine, `DESCRIPTION`, scope, and build checks (`references/vignettes.md`).
- Use domain skills for hydrological, geospatial, climate, or stochastic-method checks.
- Use `testing-policy` for the check budget — whether a test is warranted at all, how many, and how far down the validation ladder to run. This skill defines what the ladder *is* and what a good test asserts; it never decides how much.
- Use `r-testthat` for how testthat behaves: mocking scope, snapshots, fixtures, helper and setup files, cleanup, skips, and parallel runs.

## Design stance

Default to **prototype-first** unless the user explicitly requests an **API-focused** approach.

Prototype-first means:

- optimize for clarity, directness, inspectability, and speed of iteration
- prefer flat inputs, simple function signatures, transparent control flow
- prefer direct parameter passing over nested config objects
- bias toward deleting, flattening, merging before adding abstractions
- keep only the minimum structure needed for the current workflow
- avoid generalized APIs, wrapper layers, compatibility shims, factories, registries, abstraction for hypothetical reuse

Switch to API-focused only when the task explicitly concerns stable public interfaces, packaging, deployment, release, or multi-user reuse. Do not infer CRAN-grade standards unless the task explicitly concerns release, checks, documentation, exports, or interface stability.

Prototype-first affects architecture choice — not scientific rigor, numerical care, namespace discipline, or error hygiene.

---

## Invariants

These hold whether or not `references/hazards.md` is loaded; it carries the reasoning and the safe forms.

- **Never silently drop rows, columns, or list elements.** Handle `NULL`, `NA`, zero-length vectors, and boundary cases explicitly.
- **Seed stochastic code explicitly** with `set.seed(seed)`, or `withr::local_seed(seed)` inside a test file, and keep behavior deterministic unless randomness was requested.
- **Handle `NA`, `NaN`, and `Inf` intentionally.** Never let an `na.rm = TRUE` default stand in for a decision about missing data.
- **Signal errors with `stop()` / `rlang::abort()` and a specific message**; never let a failure surface as a silent `NULL` or a warning the caller ignores.
- **Every export is declared** — `@export` plus a regenerated `NAMESPACE`; never edit `NAMESPACE` by hand.
- **State the reason and expected effect whenever numerical behavior changes.**

## Change discipline

- **Minimal diff.** Touch only what is necessary. No style-only reformats, renames, or file moves.
- **Public API stability by default.** Do not change exported function names, arguments, defaults, return types, column names, or classes unless explicitly instructed.
- **Prototype-first exception.** If the user explicitly says backward compatibility is not needed, remove compatibility layers, legacy wrappers, and unnecessary API-preservation scaffolding rather than preserving them.
- **No silent behavior changes.** Any change to user-visible outputs, warnings, errors, or messages must be documented in the final summary.

## Required workflow

Apply write steps only within the assigned mode: review inspects and reports; test-only work changes tests and permitted fixtures, not production code. Formatting and generated-artifact updates respect the same boundary. Take the mode from what the request authorizes: a question, a concern, or a request to look at code is review, and a request to change, fix, or add is implementation. When it is unclear whether edits are wanted, review and ask before editing.

1. **Read first.** Open the narrowest relevant set of files: implementation, tests, `DESCRIPTION`, `NAMESPACE`, docs.
2. **Determine the design stance.** Decide whether the task is prototype-first or explicitly API-focused.
3. **Load what the change touches.** `references/style-and-docs.md` before writing or restyling code; `references/hazards.md` before touching data handling, numerics, exports, or condition paths; `references/r-validation.md` when a test is on the budget; `references/vignettes.md` before touching anything under `vignettes/`.
4. **Inspect before rewriting.** Identify which parts contain substantive logic and which are wrappers, restructuring layers, validation plumbing, or dead weight.
5. **Smallest safe fix.** Prefer the narrowest change that solves the problem. Avoid broad rewrites unless requested.
6. **Simplify first.** Before adding a new layer, ask: can something be deleted? can nested inputs be flattened? can thin wrappers be merged or removed? can direct parameter passing replace a config object?
7. **Stay locally consistent.** If a file follows a different convention throughout, follow the file; never reformat untouched code as a side effect of another change.
8. **Update co-artifacts.** If behavior or assumptions change, update tests. If exported behavior or docs change, update roxygen.
9. **Format and lint the touched files.** Run `air format` (or the project's committed formatter) only when the project has adopted one — an `air.toml` or `.air.toml`, or committed `styler` use; otherwise leave untouched lines alone. Run `lintr::lint()` against the project `.lintr` when `testing-policy` or a repository requirement selects a lint check (`references/r-workflow.md` § Formatting, § Linting).
10. **Validate before concluding.** Do not mark the task done until validation passes or was explicitly skipped with reason.

## Verification

Select relevant checks with `testing-policy` and repository requirements, including affected consumers outside touched files: parse each touched R file, run matching `testthat` tests, and run `devtools::document()` after roxygen changes, then check that `NAMESPACE` and `Rd` files are consistent. `references/r-validation.md` § Available Checks gives the commands. These are available techniques, not a mandatory sequence; reuse valid results and report the checks performed and material limitations.

Call `testthat::test_file()` only after `devtools::load_all()` in the same process; otherwise package functions are absent and produce false `could not find function` failures.

If validation fails, diagnose the failure and repair only within the assigned write scope. Otherwise, report the defect, supporting evidence, and next owner. A valid test exposing a production defect is useful evidence, not a passing check or authority to repair production code.

Always state skipped validation and residual risk in the final response.

## Output

- Summarize touched R behavior, validation commands, failures fixed, skipped checks, and remaining risk.
- Flag public API changes, changed outputs, warnings, errors, NAMESPACE changes, documentation changes, or numerical behavior explicitly.
- Report unresolved design or quality questions to the commissioning agent or user in the final report rather than hiding them in implementation notes.

---

## Review criteria

When reviewing or refactoring, evaluate against:

- correctness
- numerical stability
- scientific transparency
- unnecessary abstraction
- hidden assumptions
- API complexity relative to current task needs
- maintainability for the current project stage

Flag: accidental complexity · dead layers · weak naming · mismatched abstractions · fragile argument plumbing · unnecessary backward-compatibility burden · unverified assumptions.

For refactor proposals, default to the simplest scientifically adequate design — not the most software-engineered one.

---

## References

- Writing, restyling or reviewing code shape, including roxygen2 blocks: `references/style-and-docs.md`
- Writing anything with data, numerics, dependencies, exports, S3 methods, performance limits, or condition handling: `references/hazards.md`
- Diagnosing a failure, choosing a validation command, re-checking the package surface, or writing an authorized test: `references/r-validation.md`
- Working through a package change with devtools, formatting with `air`, or updating `NEWS.md`: `references/r-workflow.md`
- Touching anything under `vignettes/`: `references/vignettes.md`; start the front matter of a new Quarto vignette from `references/vignette-quarto-defaults.yml`

When using `rlang-patterns` or `r-oop`, read the corresponding corrections in `references/hazards.md` § Specialist example corrections before adapting their examples.

For project layout and packaging conventions, consult the `project-system` skill's references; for environment management, use `pixi-env` (pixi-managed repositories) and `scientific-workflows`.
