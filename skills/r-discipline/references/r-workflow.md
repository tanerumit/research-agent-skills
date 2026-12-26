# R Workflow Reference

The devtools loop for a package change: run, test, document, check, format. Read when working inside an R package rather than a standalone script. Code shape is `style-and-docs.md`; hazards are `hazards.md`; what a test asserts is `r-validation.md`.

## Fast command map

```bash
# Load the package for a check in this process (equivalent: pkgload::load_all('.'))
Rscript -e "devtools::load_all()"

# Run everything
Rscript -e "devtools::test(stop_on_failure = TRUE)"

# Run the tests for one source file — the narrowest useful loop while editing R/foo.R
Rscript -e "devtools::test_active_file('R/foo.R', stop_on_failure = TRUE)"

# Run a single test block by its description
Rscript -e "devtools::test_active_file('R/foo.R', desc = 'handles empty input', stop_on_failure = TRUE)"

# Run tests whose file names match a pattern
Rscript -e "devtools::test(filter = '^foo', stop_on_failure = TRUE)"

# Run one test file directly
Rscript -e "devtools::load_all(); testthat::test_file('tests/testthat/test-foo.R', stop_on_failure = TRUE)"

# Regenerate Rd + NAMESPACE after any roxygen or export change
Rscript -e "devtools::document()"

# Full package check
Rscript -e "devtools::check()"

# Check the pkgdown site builds, when the package has one
Rscript -e "pkgdown::check_pkgdown()"

# Format — only with an adopted formatter (air.toml / .air.toml); pass only the files changed by this task
air format R/foo.R tests/testthat/test-foo.R

# Lint — when a lint check is selected; same files, after any formatting
Rscript -e "lintr::lint('R/foo.R')"
```

Each `Rscript` command starts a separate process; loading in one does not prepare another. The test commands propagate failures to the shell; interactive calls may omit `stop_on_failure`. Choose the narrowest call that covers the affected behavior and consumers, using `testing-policy` and repository requirements. Use `test_active_file`, `test()`, or `check()` as applicable; finishing a task does not itself require a broader rerun.

### Windows PowerShell

Use `R.exe CMD` for R subcommands such as `R.exe CMD check`. PowerShell can resolve bare `R` to its `Invoke-History` alias.

When a test filter contains alternation (`|`), put the call in a scratch `.R` script and run it from the package root, for example with `Rscript path/to/check-tests.R`. This keeps the pattern out of Windows command-line parsing.

```r
devtools::test(filter = "^(foo|bar)$", stop_on_failure = TRUE)
```

## Formatting

Format only when the project has adopted a formatter: an `air.toml` or `.air.toml` (run `air format <touched-files>`) or committed `styler` use (follow the project's invocation). Run it after generating or substantially editing code, and before the check.

Without an adopted formatter, do not format whole files: leave untouched lines alone, match the surrounding style in the lines you change. Even with one, the local-consistency rule in `SKILL.md` still applies, so run the formatter over the files the task touched rather than the whole tree in an unrelated change.

## Linting

When `testing-policy` or a repository requirement selects a lint check, run `lintr::lint(<file>)` on each touched file, after any formatting. lintr reads the project's `.lintr`; new R and hybrid projects get the standard one from the `project-system` template (tidyverse defaults plus `|>`, no implicit assignment, `TRUE`/`FALSE`, no `setwd()` / `sapply()`).

- **No `.lintr` in the repository:** lint with lintr's defaults (the tidyverse guide) and propose adding the standard file as a separate change; don't add it inside an unrelated task.
- **Scope:** fix lints on lines the task wrote or changed. Report pre-existing lints in untouched code instead of fixing them (local-consistency rule).
- **Suppression:** `# nolint: <linter_name>.` on the line, with a reason, only when the rule is wrong for that line. Change `.lintr` for project-wide disagreement, not per-line comments.
- lintr is a development tool: don't add it to `DESCRIPTION`.

## Debugging pattern

1. Reproduce with one failing test — the narrowest one that shows the defect.
2. Add a temporary `browser()` or print at the narrowest branch.
3. Inspect classes, lengths, names, and missing values (`str()`, `class()`, `length()`, `is.na()`).
4. Remove the debug scaffolding before finalizing.

`r-validation.md` § Diagnosing a failure has the wider rules; this is the R-local mechanic.

## `NEWS.md`

A package that ships `NEWS.md` gets one bullet per user-facing change — new behavior, changed defaults, fixed bugs, breaking changes. Skip it for internal refactors, test-only edits, and small documentation fixes; a changelog that records everything records nothing.

Put the function name early in the bullet, reference the issue or PR in parentheses before the closing period — `(#123).` — and order bullets alphabetically by function name, with bullets that name no function first.

---

*Command set cross-checked against `_external/r-package-development` (posit-dev/skills, Simon Couch) — invocations are devtools/air API, documented here so this skill answers without a second skill loaded.*
