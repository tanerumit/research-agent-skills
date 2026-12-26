# policy_checks.R
#
# Repository policy checks for R source and test files.
#
# Purpose
# -------
# This script enforces a small set of repository-level coding rules by scanning
# .R files and stopping with an error if forbidden patterns are found.
#
# Current rules
# -------------
# - no_setwd:
#     Disallow setwd(). Projects should use project-relative paths instead of
#     changing the working directory inside code.
#
# - no_library_require:
#     Disallow library() and require() calls in package code under R/. Dependencies
#     should be handled explicitly elsewhere (e.g. DESCRIPTION, NAMESPACE, or
#     qualified calls like pkg::fun()).
#
# - no_equals_null:
#     Disallow `x == NULL` and `NULL == x`. In R, use is.null(x) instead.
#
# Scope
# -----
# By default, this script checks:
# - R/
# - tests/
#
# It ignores files matching:
# - renv/
# - docs/
# - inst/extdata/
#
# Typical use
# -----------
# Source or run this script as part of a local validation step or CI check.
# If any forbidden patterns are found, the script stops with a readable summary
# showing file, line number, rule name, and offending line text.
#
# Example output
# --------------
# Forbidden patterns found:
# - R/example.R:12 [no_setwd] setwd("C:/tmp")
# - tests/testthat/test-x.R:8 [no_equals_null] if (x == NULL) ...
#
# Notes
# -----
# - This is a simple regex-based guard, not a full parser.
# - Comment lines, including roxygen examples, are not checked.
# - It is intentionally narrow and easy to edit.
# - Add or remove rules by modifying the `patterns` object below.

stop_if_forbidden_patterns <- function(
    paths,
    patterns,
    ignore_regex = NULL
) {
  # Validate inputs ------------------------------------------------------------
  if (!is.character(paths) || length(paths) == 0L) {
    stop("`paths` must be a non-empty character vector.")
  }
  
  if (!is.character(patterns) || length(patterns) == 0L) {
    stop("`patterns` must be a non-empty character vector.")
  }
  
  if (!is.null(ignore_regex) &&
      (!is.character(ignore_regex) || length(ignore_regex) != 1L)) {
    stop("`ignore_regex` must be NULL or a single regex string.")
  }
  
  # Resolve files --------------------------------------------------------------
  # For each input path:
  # - if it is a directory, recursively collect .R files
  # - if it is a file, include it directly
  # - if it does not exist, ignore it
  files <- unlist(lapply(paths, function(p) {
    if (!dir.exists(p) && !file.exists(p)) {
      return(character(0))
    }
    
    if (file.info(p)$isdir) {
      list.files(
        p,
        recursive = TRUE,
        full.names = TRUE,
        pattern = "\\.[Rr]$"
      )
    } else {
      p
    }
  }), use.names = FALSE)
  
  files <- files[file.exists(files)]
  
  # Optionally exclude ignored paths ------------------------------------------
  if (!is.null(ignore_regex)) {
    files <- files[!grepl(ignore_regex, files)]
  }
  
  # Scan files ----------------------------------------------------------------
  hits <- list()
  
  for (f in files) {
    lines <- readLines(f, warn = FALSE, encoding = "UTF-8")
    is_comment <- grepl("^\\s*#", lines, perl = TRUE)
    
    for (pat_name in names(patterns)) {
      pat <- patterns[[pat_name]]
      idx <- which(!is_comment & grepl(pat, lines, perl = TRUE))
      
      if (length(idx) > 0L) {
        hits[[length(hits) + 1L]] <- data.frame(
          file = f,
          rule = pat_name,
          line = idx,
          text = lines[idx],
          stringsAsFactors = FALSE
        )
      }
    }
  }
  
  # Report and fail if any violations were found -------------------------------
  if (length(hits) > 0L) {
    out <- do.call(rbind, hits)
    
    msg <- paste(
      "Forbidden patterns found:",
      paste(
        sprintf("- %s:%d [%s] %s", out$file, out$line, out$rule, out$text),
        collapse = "\n"
      ),
      sep = "\n"
    )
    
    stop(msg, call. = FALSE)
  }
  
  invisible(TRUE)
}

# Named regex rules ------------------------------------------------------------
patterns <- c(
  # Disallow changing the working directory inside code
  no_setwd = "\\bsetwd\\s*\\(",
  
  # Disallow library() / require() calls
  no_library_require = "\\b(library|require)\\s*\\(",
  
  # Disallow direct NULL equality checks; use is.null(x) instead
  no_equals_null = "==\\s*NULL\\b|\\bNULL\\s*=="
)

# Run repository policy checks -------------------------------------------------
stop_if_forbidden_patterns(
  paths = c("R", "tests"),
  patterns = patterns[names(patterns) != "no_library_require"],
  ignore_regex = "^(renv/|docs/|inst/extdata/)"
)
stop_if_forbidden_patterns(
  paths = "R",
  patterns = patterns["no_library_require"]
)
