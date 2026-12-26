---
name: r-testthat
description: >
  Use when writing, fixing or reorganizing testthat 3 tests in an R package and the question is how testthat
  behaves: local_mocked_bindings() scope or leaking mocks, mocking base, imported or `pkg::` functions,
  snapshot tests and their review, transforms and variants, fixtures and test_path(), helper versus setup
  files, withr cleanup and seeds, skips, parallel runs, or a test that passes alone but fails in the suite or
  on CI. Not for how much to test (testing-policy), what a good R test asserts (r-discipline), or stochastic
  baselines and fingerprints (scientific-workflows).
theme: software
version: v0.1.0
---

# testthat mechanics

## Scope

How testthat 3 scopes, records, loads and skips, for an agent that already writes R tests. `testing-policy` decides whether a test is warranted and how far to run checks; `r-discipline` (its validation reference, § Testing guidance) decides what a test should assert and how to run focused tests; `scientific-workflows` owns stochastic baselines and fingerprints. Setup, running scales and the expectation catalogue are out of scope: read `?testthat` or the package vignettes when needed.

## Rules

1. **A `local_*()` effect ends when the frame that owns it exits.** Inside `test_that()` that is the test; at the top level of a test file it is the rest of the file; in `setup*.R` it is the run, through `teardown_env()`. A helper that wraps `local_*()` must take `env = parent.frame()` and pass it on (`.local_envir` for withr, `.env` for `local_mocked_bindings()`, `frame` for the method and class mocks), or the effect is undone when the helper returns. A helper must not return a path it created locally: the path is gone once the helper exits.
2. **Never pass a namespace as `.env` to `local_mocked_bindings()`.** `.env` is the frame whose exit restores the binding, not the place to mock; a namespace never exits, so the mock persists for the session and every later file tests the stub. Bindings are found in the package under test automatically.
3. **Mock where the call resolves.** Internal and `@importFrom` functions mock by name. A base function needs a binding in the package first (`interactive <- NULL` in `R/`), because the namespace is locked under `R CMD check`. For a `pkg::fun()` call, wrap it in an internal function and mock the wrapper; `.package` rewrites another package's namespace for all its callers. A function captured before the mock was set, such as one stored in a list at package load, still runs the original.
4. **Keep one real path.** When a file mocks expensive internals, at least one test runs them unmocked and asserts what only a real run produces. Mock boundaries (network, files, interactive input, slow external tools), not the logic under test, and time the real path before mocking for speed.
5. **Snapshot what people read, not numbers.** Use `expect_snapshot()` for print and summary methods, messages and error text; assert values with `expect_equal()` and its tolerance. When a snapshot prints numbers, choose fixture values whose displayed digits are not a rounding midpoint and cannot print as `-0`: C libraries break `1.5625` to three decimals differently across platforms.
6. **Never accept a snapshot unread.** A changed snapshot writes a `.new` file beside the old one; read the diff with `snapshot_review()`, then `snapshot_accept()` or `snapshot_reject()`. Commit `_snaps/` with the test: a new snapshot fails on CI from testthat 3.3.0.
7. **Leave the session as you found it.** Change options, environment variables, the working directory, the RNG and files through withr (`local_options()`, `local_envvar()`, `local_dir()`, `local_seed()`, `local_tempfile()`, `local_tempdir()`), never through bare `options()`, `Sys.setenv()`, `setwd()` or `set.seed()`. `test_that()` does not restore the RNG, so a bare `set.seed()` changes the random stream of every later test; `withr::local_seed(seed)` is the test-file form of r-discipline's explicit-seed rule.
8. **Write only to temporary paths; read fixtures through `test_path()`.** `test_path("fixtures", "x.rds")` resolves to `tests/testthat/` both interactively and under `R CMD check`; relative paths do not. Keep the code that regenerates a fixture beside it and out of the test run.
9. **A skip names what is missing.** Gate capability that can genuinely be absent (a system library, credentials, a platform feature) with a named helper such as `skip_if_no_netcdf()` in a helper file; never skip to silence a failure.

## Procedure

1. **Place the code.** Follow the file-placement table below. Load `references/mechanics.md` when the work involves mock forms beyond Rules 2–3 (S3, S4 or R6 methods, value sequences), snapshot options, parallel execution, skip semantics or a testthat 2 idiom.
2. **Write the test** under Rules 1–9, using the existing helpers and fixtures of the suite before adding new ones.
3. **Run it twice: alone, then with its neighbours.** Run the file by itself, then the full suite. When results differ, apply *Order-dependent failures* below before changing the test.
4. **Snapshots.** Run new or changed snapshot tests locally; review each `.new` file before accepting; commit the snapshot with the test that produced it.

### File placement

| Need | Put it in | Loaded by |
|---|---|---|
| Tests for `R/foo.R` | `test-foo.R` | test runs, in alphabetical order |
| Constructors, custom expectations, skip helpers, `local_*()` fixtures | `helper-*.R`, definitions only | `devtools::load_all()` and test runs |
| Run-wide side effects (quiet options, a cache folder) | `setup.R`, undone with `teardown_env()` | test runs only, not `load_all()` |
| Static input data | `fixtures/`, read through `test_path()` | the tests that read it |

Top-level code in a helper runs at every `load_all()`, so a helper defines functions and changes no state. Other files under `tests/testthat/` are not sourced.

### Order-dependent failures

A test that passes alone and fails in the suite, or the reverse, has leaked state or depends on it.

- Search the files that run earlier for `.env =` in mocks, bare `options()`, `Sys.setenv()`, `setwd()`, `set.seed()`, and writes into `tests/`.
- Run `devtools::test(shuffle = TRUE)` to expose order dependencies within files.
- Register `set_state_inspector()` in `setup.R` to report options, environment variables or the search path changed by a file.
- Compare a mocked internal before and after the suspect file, e.g. `pkg:::f(x)`: an unchanged stub means a mock leaked.

## Checks

- Every mock is undone at the end of its test or file, and the real path of mocked code runs somewhere in the suite.
- Snapshots contain no paths, timestamps, durations or platform-dependent digits, or use a `transform` that removes them.
- The file passes alone and in the full suite.

## Output

The test changes, the commands run (file alone, full suite), and any snapshot accepted with a one-line reason for its change.

## References

- How do S3/S4/R6 mocking, sequences, snapshot options, parallel runs, skip semantics and testthat 2 migrations work? `references/mechanics.md`
