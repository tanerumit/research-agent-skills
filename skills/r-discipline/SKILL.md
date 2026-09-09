---
name: r-discipline
description: >
  Use when implementing, debugging, refactoring, reviewing, testing, or
  optimizing R code.
  Trigger when testthat, devtools, roxygen2, NAMESPACE, S3, package checks,
  imports, errors, numerics, or performance are involved.
  Invoke when an R diff needs correctness and simplicity review.
theme: r
version: v0.5.0
---

# R Discipline

## Scope

Cross-project R coding discipline for implementation, review, package checks, tests, roxygen2 docs, namespace hygiene, S3 methods, numerical care, performance, and validation. Apply it after repo instructions and local style.

## Non-Goals

- Use `project-system` for repository layout, package scaffolding, or where-file-belongs decisions.
- Use `r-vignettes`, `tutorial-authoring`, and Quarto skills when the primary deliverable is vignette prose or document format.
- Use domain skills for hydrological, geospatial, climate, or stochastic-method checks.
- Use `testing-policy` for the check budget — whether a test is warranted at all, how many, and how far down the validation ladder to run. This skill defines what the ladder *is* and what a good test asserts; it never decides how much.
- Use a role when the task is delegation through a specialized agent rather than direct R guidance.
- Treat the role/skill boundary as persona versus rulebook: this skill supplies R rules; roles own bounded deliverables.

Operational skill for all R code work in Ümit's portfolio. Folds together what used to live in `r-coding`, `r-style-guide`, and the older `r-discipline` policy layer. Repo-specific rules in `AGENTS.md` or `CLAUDE.md` always apply on top.

Stay locally consistent with the touched file. If a file follows a different convention throughout, follow the file — never reformat untouched code as a side effect of another change.

## When to use

- Implement, refactor, or debug R functions.
- Fix failing `testthat` tests or write new tests for changed behavior.
- Improve performance through vectorization, preallocation, or algorithmic simplification.
- Update `roxygen2` docs and regenerate `Rd` / `NAMESPACE`.
- Resolve package-check issues — imports, `NOTES`/`WARNINGS`, `Rd` problems.
- Review an R diff for correctness, contract drift, or unnecessary complexity.

## Operating mode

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
- **Seed stochastic code explicitly** with `set.seed(seed)`, and keep behavior deterministic unless randomness was requested.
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

1. **Read first.** Open the narrowest relevant set of files: implementation, tests, `DESCRIPTION`, `NAMESPACE`, docs.
2. **Determine the mode.** Decide whether the task is prototype-first or explicitly API-focused.
3. **Load what the change touches.** `references/style-and-docs.md` before writing or restyling code; `references/hazards.md` before touching data handling, numerics, exports, or condition paths; `references/r-validation.md` when a test is on the budget.
4. **Inspect before rewriting.** Identify which parts contain substantive logic and which are wrappers, restructuring layers, validation plumbing, or dead weight.
5. **Smallest safe fix.** Prefer the narrowest change that solves the problem. Avoid broad rewrites unless requested.
6. **Simplify first.** Before adding a new layer, ask: can something be deleted? can nested inputs be flattened? can thin wrappers be merged or removed? can direct parameter passing replace a config object?
7. **Stay locally consistent.**
8. **Update co-artifacts.** If behavior or assumptions change, update tests. If exported behavior or docs change, update roxygen.
9. **Format the touched files** with `air format` (or the project's committed formatter) before validating.
10. **Validate before concluding.** Do not mark the task done until validation passes or was explicitly skipped with reason.

## Verification

Run the steps `testing-policy`'s resolved scope authorizes, and report results. At `rapid` — the default — run them against the **touched files only**, and count the whole invocation as that scope's one check command. At `release`, run them repository-wide, including `devtools::check()`. This ladder defines *what* to run; it does not decide *how far*.

1. **Parse check** — every touched R file:

   ```bash
   Rscript -e "parse(file='R/<touched-file>.R')"
   ```

2. **Unit tests** — if a matching test file exists:

   ```bash
   Rscript -e "testthat::test_file('tests/testthat/test_<touched>.R')"
   ```

3. **Roxygen** — if any documentation changed:

   ```bash
   Rscript -e "devtools::document()"
   ```

   Then verify `NAMESPACE` and `Rd` files are consistent.

If a validation step fails, fix it before concluding, unless the user explicitly asked for analysis only.

Always state skipped validation and residual risk in the final response.

## Output

- Summarize touched R behavior, validation commands, failures fixed, skipped checks, and remaining risk.
- Flag public API changes, changed outputs, warnings, errors, NAMESPACE changes, documentation changes, or numerical behavior explicitly.
- Hand off unresolved design or quality questions to code review rather than hiding them in implementation notes.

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

- `references/style-and-docs.md` — naming, formatting, signatures, roxygen2 blocks, pipe usage, comments. Read while writing or reviewing code shape.
- `references/hazards.md` — patterns that fail silently, dependency rules, data integrity, numerical safety, error handling, NAMESPACE and S3 discipline, performance. Read before writing anything with data, numerics, exports, or condition handling.
- `references/r-validation.md` — the validation command map, the package surface to re-check, what a good test asserts once `testing-policy` has authorized one, and automated-enforcement defaults.
- `references/r-workflow.md` — the devtools loop for a package change: command map, `air` formatting, the debugging pattern, and `NEWS.md`.

For cross-project conventions (project layout, packaging, environment management), consult the `project-system` skill's references.
