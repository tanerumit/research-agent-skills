# Run with Rscript tests/test-policy-checks.R from the skill directory.
# An optional scanner path permits checking a previous implementation.
args <- commandArgs(trailingOnly = TRUE)
scanner <- normalizePath(
  if (length(args)) args[[1]] else "scripts/policy_checks.R",
  winslash = "/", mustWork = TRUE
)

check_case <- function(files, expected_rule = NULL) {
  fixture <- tempfile("r-policy-", tmpdir = tempdir())
  dir.create(fixture)
  fixture <- normalizePath(fixture, winslash = "/", mustWork = TRUE)
  stopifnot(startsWith(fixture, paste0(normalizePath(tempdir(), winslash = "/"), "/")))
  previous <- setwd(fixture)
  on.exit({
    setwd(previous)
    unlink(fixture, recursive = TRUE)
  }, add = TRUE)
  for (path in names(files)) {
    dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
    writeLines(files[[path]], path)
  }
  failure <- tryCatch({
    sys.source(scanner, envir = new.env(parent = baseenv()))
    NULL
  }, error = conditionMessage)
  if (is.null(expected_rule)) {
    if (!is.null(failure)) stop(failure)
  } else {
    stopifnot(!is.null(failure), grepl(paste0("[", expected_rule, "]"), failure, fixed = TRUE))
  }
}

# A standard test bootstrap is valid, while package source may not attach dependencies.
check_case(list("tests/testthat.R" = c("library(testthat)", "library(example)")))
for (call in c("library(example)", "require(example)")) {
  check_case(list("R/example.R" = call), "no_library_require")
}

# Comments are not calls, so a documented example or a warning in prose is valid.
check_case(list("R/example.R" = c(
  "#' @examples", "#' library(example)", "  # Never call setwd() here", "f <- function(x) x"
)))
# A comment does not hide the call below it.
check_case(list("R/example.R" = c("# library(example)", "library(example)")), "no_library_require")

# Both trees retain the other policies, including nested tests.
for (path in c("R/example.R", "tests/testthat/test-example.R")) {
  check_case(setNames(list('setwd("elsewhere")'), path), "no_setwd")
  for (comparison in c("x == NULL", "x==NULL", "NULL==x")) {
    check_case(setNames(list(comparison), path), "no_equals_null")
  }
}
cat("PASS: test bootstrap accepted; package imports and shared rules enforced (13 cases).\n")
