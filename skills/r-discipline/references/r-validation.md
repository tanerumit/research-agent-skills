# R Validation

## Minimum Checks

- Parse every touched R file.
- Run matching `testthat` tests when they exist.
- Run `devtools::document()` after roxygen or namespace-affecting changes.
- Inspect `NAMESPACE` and generated `Rd` files after documentation changes.

## Package Surface

- Check imports and `@importFrom` directives after dependency changes.
- Search for stale `pkg::fun` calls when removing dependencies.
- Report skipped checks and residual risk.

## Testing guidance


Everything below applies **once `testing-policy` has authorized a test at all** — it owns whether one is warranted and how many. This section only says what a test should assert and how it should be written once one is on the budget. Keeping an *existing* test in sync with changed behavior is ordinary co-artifact work (see the workflow step above) and needs no budget.

- Prefer deterministic tests; use explicit seeds for stochastic code.
- Cover, **within the budget**: input validation; `NA` / empty / constant cases; return structure (`class`, names, dimensions); key edge conditions. This is a menu of what a test can assert, not a quota to fill — one strong test beats four shallow ones.
- Group tests by function or function family: tests for `R/foo.R` live in `tests/testthat/test-foo.R`, and a new test goes beside the existing ones it resembles.
- **Prefer a specific expectation over `expect_true()` / `expect_false()`.** `expect_equal`, `expect_named`, `expect_s3_class` and friends print what they compared; a bare truth assertion prints only that `FALSE` was not `TRUE`.
- **Snapshot errors and warnings rather than matching them.** `expect_snapshot(error = TRUE)` for an error and `expect_snapshot()` for a warning keep the full rendered text under review, where `expect_error(regexp = ...)` pins a fragment and passes on a message that has drifted around it.
- Keep tests minimal and comment them sparingly — a test whose intent needs a paragraph is usually two tests.
- Keep fixtures small and local.

For testthat mechanics once a test is on the budget — expectations, snapshot testing, fixtures and test data, mocking, file organization, and testthat 3 idiom — use `testing-r-packages`. The bullets above are the summary; that skill is the reference, and it is maintained upstream by testthat's own authors.

## Automated enforcement

Three layers, cheapest first:

- **Format** — `air format .` on the touched files after generating or editing code (`r-workflow.md` § Formatting). Formatting arguments belong to the tool, not to review.
- **Package check** — `devtools::check()` when the scope is `release`; `testing-policy` decides when that fires.
- **Policy scan** — the bundled regex scanner below, for the rules no formatter enforces.

A regex-based scanner ships at `scripts/policy_checks.R`. Currently flags `setwd()`, `library()` / `require()` inside package code, and `x == NULL` / `NULL == x` comparisons. Run from a project root:

```bash
Rscript path/to/scripts/policy_checks.R
```

By default it scans `R/` and `tests/`, ignoring `renv/`, `docs/`, and `inst/extdata/`. Edit the script to add rules — it is intentionally narrow and easy to extend.
