# testthat mechanics reference

Checked against testthat 3.3.2 and its vignettes (`vignette("mocking")`, `"snapshotting"`, `"special-files"`, `"test-fixtures"`, `"skipping"`, `"parallel"`, `"third-edition"`). Features marked 3.3.0 need `testthat (>= 3.3.0)` in `DESCRIPTION`.

## Mocking

| Target | Form |
|---|---|
| Internal or `@importFrom` function | `local_mocked_bindings(f = function(...) value)` |
| Base function | add `f <- NULL` in `R/`, then mock `f` by name |
| `pkg::f()` call | wrap in an internal `my_f()` and mock `my_f` |
| `interactive()` | call `rlang::is_interactive()` in package code; set `withr::local_options(rlang_interactive = FALSE)` in the test |
| S3 method (3.3.0) | `local_mocked_s3_method("print", "myclass", function(x, ...) ...)`; `definition = NULL` removes the method |
| S4 method (3.3.0) | `local_mocked_s4_method("show", "MyClass", function(object) ...)` |
| R6 class (3.3.0) | `local_mocked_r6_class(MyClass, public = list(fetch = function() ...))`; takes the class object and method lists; subclasses keep the original |
| Successive return values | `local_mocked_bindings(readline = mock_output_sequence("3", "n"))`; errors when exhausted unless `recycle = TRUE` |

`with_mocked_bindings(code, ...)` scopes a mock to one expression. Mocking a name that has no binding errors, which catches a typo or a renamed internal. To assert how a mock was called, record arguments into a variable in the test frame with `<<-` and check them after the call.

A test file whose tests share a heavy mock set should define one `local_*_mocks(env = parent.frame())` helper and call it inside each test, not once at file top level. Top-level mocks apply to every later test in the file and must be re-run by hand before debugging any one of them.

## Snapshots

- `expect_snapshot(code, error = FALSE, transform = NULL, variant = NULL, cnd_class = FALSE)`. Code that errors needs `error = TRUE`, or the snapshot fails. `cnd_class = TRUE` records condition classes in the output.
- `transform = function(lines) gsub(...)` rewrites volatile text before comparison: temp paths, timestamps, durations, memory addresses, version strings.
- `variant = "<name>"` stores the snapshot under `_snaps/<name>/`. Use it only for a genuine platform or dependency-version difference, and record every variant on the platform that produces it.
- `test_that()` already sets `local_reproducible_output()`: width 80, no colour, no Unicode, `lang = "C"`. Change width inside the test with `local_reproducible_output(width = ...)`, not `options(width = )`.
- `expect_snapshot_value(x, style = "json2")` records a structured value; `"deparse"` suits small R objects. `"serialize"` is opaque in review and changes across R versions. Pass `tolerance` for doubles.
- `expect_snapshot_file(path, name)` records a generated file such as a plot or report; a change writes `<name>.new.<ext>` beside it.
- Snapshot expectations need a test file and test name, so they do not work at the console. Run them through `devtools::test(filter = )` or `testthat::test_file()` after `load_all()`.
- A deleted or renamed test loses its snapshot entry the next time its file runs; a file with no remaining snapshots loses its `.md` file the next time the whole suite runs. Rename a test and its snapshot together, then review the regenerated entry.
- On CRAN, `expect_snapshot()` returns without passing or failing unless `cran = TRUE`.
- Do not hand-edit `_snaps/*.md`. Each file ends with two newlines, and an editor that strips one loses the last snapshot on older testthat versions.
- When a snapshot fails only on CI, fetch the `.new` file (`snapshot_download_gh()` on GitHub Actions, 3.3.0) and review it locally with `snapshot_review()`.

## Skips

- A skip inside `test_that()` ends that test; a skip at file top level skips the rest of the file.
- `skip_on_cran()` runs the test only when `NOT_CRAN` is `"true"`; devtools sets it, plain `R CMD check` does not. `local_on_cran(TRUE)` (3.3.0) simulates CRAN within a test.
- `skip_on_ci()`, `skip_on_os()`, `skip_on_covr()` and `skip_unless_r(">= 4.2")` (3.3.0) cover the common environment gates.
- Gate opt-in slow tests on an environment variable through a named helper, e.g. `skip_unless_slow()` testing `Sys.getenv("RUN_SLOW_TESTS") == "true"`, so the reporter shows the reason.
- A test with no expectations reports as skipped (`Reason: empty test`), which can hide a test whose assertions sit in an untaken branch.
- `try_again(times, code)` (3.3.0) retries code that fails for reasons outside the package. Prefer a skip or a mock for anything the package controls.

## Parallel runs

- Enable with `Config/testthat/parallel: true` and `Config/testthat/edition: 3` in `DESCRIPTION`. Set worker count with `TESTTHAT_CPUS` in `.Renviron`.
- The unit of parallelism is the file. Each worker loads testthat and the package and runs the setup files. State persists across the files one worker runs, so a file that leaks state breaks a different, randomly chosen file.
- Resources a test creates must live in the session temporary directory (`withr::local_tempdir()`), never at a fixed path under `tests/`, or workers collide.
- List long-running files in `Config/testthat/start-first: <glob>, <glob>` to start them first.
- Snapshots work in parallel. Reporters that need per-test timing, such as `JunitReporter`, do not.

## Diagnosis tools

- `devtools::test(shuffle = TRUE)` (3.3.0) reorders top-level expressions within each file to expose order dependencies.
- `set_state_inspector(function() list(options = options(), envvars = Sys.getenv(), search = search()))` in `setup.R` reports which file changed global state.
- `devtools::test(reporter = "slow")` (3.3.0) lists the slowest tests before you mock or skip for speed.
- Under `R CMD check`, a failing expectation writes a reprex to `_problems/` (3.3.0); `TESTTHAT_PROBLEMS=false` disables it.

## Migrating testthat 2 idioms

| testthat 2 | testthat 3 |
|---|---|
| `context("...")` | delete; the file name is the context |
| `expect_equivalent(x, y)` | `expect_equal(x, y, ignore_attr = TRUE)` |
| `expect_is(x, "cls")` | `expect_s3_class()`, `expect_s4_class()`, `expect_r6_class()` (3.3.0) or `expect_type()` |
| `expect_known_output()`, `expect_known_value()` | `expect_snapshot()`, `expect_snapshot_value()` |
| `with_mock()`, `local_mock()` | `local_mocked_bindings()`; the old functions are defunct from 3.3.0 |
| `setup()`, `teardown()` in a test file | `setup.R` with `withr::defer(..., teardown_env())`, or `local_*()` in the test |
| `teardown*.R` | `setup.R` with `teardown_env()` |

A file that cannot be migrated yet can call `local_edition(2)` at its top level while the package declares edition 3.
