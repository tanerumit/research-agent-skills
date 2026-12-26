# R Validation

## Available Checks

Select from these with `testing-policy` and repository requirements; their presence is not a mandate to run every tool. Include relevant consumer tests even when their files are unchanged.

- Parse every touched R file: `Rscript -e "parse(file='R/<touched-file>.R')"`.
- Run matching `testthat` tests when they exist: `Rscript -e "devtools::test(filter = '<touched>', stop_on_failure = TRUE)"`. Use `testthat::test_file(..., stop_on_failure = TRUE)` only after `devtools::load_all()` in the same process; otherwise package functions may be absent and produce false `could not find function` failures.
- Run `devtools::document()` after roxygen or namespace-affecting changes: `Rscript -e "devtools::document()"`.
- Inspect `NAMESPACE` and generated `Rd` files after documentation changes.

For test filters with alternation on Windows, see [Windows PowerShell](r-workflow.md#windows-powershell).

## Diagnosing a failure

Use the shortest investigation that isolates the cause; an obvious error needs no ceremony.

- **Confirm the symptom.** Reproduce the reported failure, not a nearby one, with the smallest practical trigger: an existing failing test first.
- **Probe to discriminate.** When several causes remain plausible, choose the probe whose outcomes differ between them, and change one thing at a time. Check data, dependencies, configuration, and the environment as causes, not only the code.
- **Check the actual failure.** A wrong result needs an expected value or an invariant; a clean exit or a matching error message does not establish the cause.
- **Stay in the assigned mode.** In review-only work, return the cause, the evidence, and the proposed repair without editing.
- **No reproduction means provisional.** A candidate fix that cannot be exercised is a hypothesis. State the observation or access that would settle it.
- **Intermittent failures.** Compare failure counts over repeated trials before and after the fix under similar conditions. One clean run proves nothing.
- **Slowdowns.** Measure before optimizing, on the same workload and environment, with repeated timings when they are noisy. Diagnose on a smaller case and verify on the original.
- **Clean up.** Remove temporary instrumentation and probes once the cause is established.

`testing-policy` decides whether the reproducing check becomes a permanent test.

Commands: `traceback()` for the last uncaught error; `debugonce(fn)` to step through the next call; a temporary `browser()` at the narrowest branch. `r-workflow.md` § Debugging pattern has the R-local sequence.

## Package Surface

- Check imports and `@importFrom` directives after dependency changes.
- Search for stale `pkg::fun` calls when removing dependencies.
- Report skipped checks and residual risk.

## Testing guidance


`testing-policy` selects the coverage needed. This section describes how to write useful tests; prefer existing coverage and add cases for meaningful uncovered behavior. Keep existing tests consistent with intended behavior changes.

- Prefer deterministic tests; use explicit seeds for stochastic code.
- Cover, **within the budget**: input validation; `NA` / empty / constant cases; return structure (`class`, names, dimensions); key edge conditions. This is a menu of what a test can assert, not a quota to fill — one strong test beats four shallow ones.
- Group tests by function or function family: tests for `R/foo.R` live in `tests/testthat/test-foo.R`, and a new test goes beside the existing ones it resembles.
- **Prefer a specific expectation over `expect_true()` / `expect_false()`.** `expect_equal`, `expect_named`, `expect_s3_class` and friends print what they compared; a bare truth assertion prints only that `FALSE` was not `TRUE`.
- **Assert condition classes when callers depend on them.** Use `expect_error(..., class = ...)` or `expect_warning(..., class = ...)` for behavior. Use snapshots for rendered message presentation; their default output omits condition classes. Assert both only when both are contractual. See `r-testthat` for snapshot mechanics.
- Keep tests minimal and comment them sparingly — a test whose intent needs a paragraph is usually two tests.
- Keep fixtures small and local.

For testthat mechanics once a test is on the budget — mocking scope, snapshots, fixtures and `test_path()`, helper and setup files, withr cleanup, skips, parallel runs, and testthat 3 idiom — use `r-testthat`. The bullets above decide what a test asserts; that skill covers how testthat scopes, records, loads and skips.

## Automated enforcement

Four layers, cheapest first:

- **Format** — when the project has adopted `air` or `styler`, pass touched file paths to it after generating or editing code (`r-workflow.md` § Formatting); otherwise skip it. Formatting arguments belong to the tool, not to review.
- **Lint** — when a lint check is selected, `lintr::lint()` on the same files against the project `.lintr` (`r-workflow.md` § Linting) for the tidyverse rules a formatter cannot fix: naming, `T`/`F`, implicit assignment, pipe choice.
- **Package check** — `devtools::check()` when package impact or repository requirements call for it; `testing-policy` selects its scope and timing.
- **Policy scan** — the bundled regex scanner below, for the rules neither formatter nor linter enforces.

A regex-based scanner ships at `scripts/policy_checks.R`. Currently flags `setwd()`, `library()` / `require()` inside package code, and `x == NULL` / `NULL == x` comparisons. Run from a project root:

```bash
Rscript path/to/scripts/policy_checks.R
```

By default it scans `R/` and `tests/`, ignoring `renv/`, `docs/`, and `inst/extdata/`. The `library()` / `require()` rule applies only to `R/`; test bootstraps may attach packages. Comment lines, including roxygen examples, are not checked. Edit the script to add rules — it is intentionally narrow and easy to extend. After changing the scanner, run `Rscript tests/test-policy-checks.R` from this skill's directory.
