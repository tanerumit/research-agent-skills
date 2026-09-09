# R Workflow Reference

The devtools loop for a package change: run, test, document, check, format. Read when working inside an R package rather than a standalone script. Code shape is `style-and-docs.md`; hazards are `hazards.md`; what a test asserts is `r-validation.md`.

## Fast command map

```bash
# Load the package into the session (equivalent: pkgload::load_all('.'))
Rscript -e "devtools::load_all()"

# Run everything
Rscript -e "devtools::test()"

# Run the tests for one source file — the narrowest useful loop while editing R/foo.R
Rscript -e "devtools::test_active_file('R/foo.R')"

# Run a single test block by its description
Rscript -e "devtools::test_active_file('R/foo.R', desc = 'handles empty input')"

# Run tests whose file names match a pattern
Rscript -e "devtools::test(filter = '^foo')"

# Run one test file directly
Rscript -e "testthat::test_file('tests/testthat/test-foo.R')"

# Regenerate Rd + NAMESPACE after any roxygen or export change
Rscript -e "devtools::document()"

# Full package check
Rscript -e "devtools::check()"

# Check the pkgdown site builds, when the package has one
Rscript -e "pkgdown::check_pkgdown()"

# Format — run after generating or editing code
air format .
```

Reach for the narrowest call that covers the change: `test_active_file` while iterating on one file, `test()` before concluding, `check()` only when the scope is `release` (`testing-policy` sets that budget).

## Formatting

`air` is the current R formatter from Posit — fast, opinionated, no configuration to argue about, and it replaces hand-formatting arguments in review. Run `air format .` after generating or substantially editing code, and before the check. Where a project already commits to `styler`, follow the project.

Formatting is not a licence to reformat untouched code: the local-consistency rule in `SKILL.md` still applies, so run the formatter over the files the task touched rather than the whole tree in an unrelated change.

## Debugging pattern

1. Reproduce with one failing test — the narrowest one that shows the defect.
2. Add a temporary `browser()` or print at the narrowest branch.
3. Inspect classes, lengths, names, and missing values (`str()`, `class()`, `length()`, `is.na()`).
4. Remove the debug scaffolding before finalizing.

`bug-diagnosis` owns the wider repro loop; this is the R-local mechanic.

## `NEWS.md`

A package that ships `NEWS.md` gets one bullet per user-facing change — new behavior, changed defaults, fixed bugs, breaking changes. Skip it for internal refactors, test-only edits, and small documentation fixes; a changelog that records everything records nothing.

Put the function name early in the bullet, reference the issue or PR in parentheses before the closing period — `(#123).` — and order bullets alphabetically by function name, with bullets that name no function first.

---

*Command set cross-checked against `_external/r-package-development` (posit-dev/skills, Simon Couch) — invocations are devtools/air API, documented here so this skill answers without a second skill loaded.*
