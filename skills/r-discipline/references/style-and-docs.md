# R style, function design, and docs

Naming, formatting, signatures, roxygen2 blocks, pipe usage, and comments. Read while writing or reviewing the shape of R code, not its hazards (`hazards.md`).

## Style baseline


- **snake_case** for functions, variables, arguments, column names.
- **PascalCase** for S4 / R6 / R7 class names.
- **SCREAMING_SNAKE** for genuinely constant values, sparingly.
- **Files:** `kebab-case.R`. One topic per file. Test files mirror sources: `test-<topic>.R` matches `R/<topic>.R`.
- **2-space indent**, no tabs.
- **`<-`** for top-level assignment. `=` only for argument binding inside calls. Never `->`.
- **Base R pipe `|>`**, not `%>%` — unless the touched file already uses `%>%`.
- **Lambda shorthand `\(x)` for one-liners**, `function(x) { ... }` for anything that needs a body. `purrr::map(xs, \(x) x$name)` reads; a multi-line `\(x)` does not.
- **80-character line length.** Wrap by argument, one per line, when a call exceeds it.
- **UTF-8 only**, no BOM. Newline at end of file. No trailing whitespace.
- **One statement per line.** Don't chain with `;`.
- **Spaces around binary operators:** `x + y`, `a == b`. The one exception is `:` for sequences (`i:n`, no spaces).
- **No space inside function-call parens:** `mean(x, na.rm = TRUE)`, not `mean( x, na.rm = TRUE )`. Space after commas, never before.
- **`{` on the same line** as `function`, `if`, `for`, `while`. `}` on its own line.
- **Blank line between top-level definitions.** No blank lines at the start or end of a function body.

```r
do_thing <- function(x, threshold = 0) {
  stopifnot(is.numeric(x))
  if (length(x) == 0L) {
    return(numeric())
  }
  x[x > threshold]
}
```

### Naming substance

- **Avoid suffix-as-type** (`x_int`, `df_data`). The name should say what the value represents, not what it stores.
- **Booleans read as predicates:** `is_valid`, `has_remainder`, `should_retry`. Not `valid`, `remainder_exists`.

---

## Function design


- **Single responsibility.** A function does one thing the name describes. If you can't name it precisely, it's doing too much.
- **Argument order:** required first, then important optional, then knobs with defaults. The first argument is the data the function operates on (so it works downstream of `|>`).
- **Default values** for non-essential arguments. Required arguments take no default.
- **Validate at boundaries.** Use `stopifnot()` or explicit `if (...) stop("...")` at the top of the function for assumptions that aren't obvious from the type. State expected, received, and which argument failed.
- **One return path when feasible.** Early `return()` is fine for guard clauses; avoid scattered returns deep in branches.
- **Avoid side effects.** Functions that compute should not also write files, set options, or `assign()` to the global env. If a side effect is required, the function name should make that obvious (`save_*`, `set_*`, `write_*`).
- **Pure-data return.** Return the result; let the caller decide what to do with it. Don't `cat()` or `message()` from a pure function.

---

## Roxygen2 documentation


Document all R functions, classes, and exported objects using roxygen2.

**Required tags (in order):**

- `@title` — one-line summary (or use the first line as implicit title).
- `@description` — brief explanation of what the function does.
- `@param name type Description.` — one entry per argument; include expected type/class.
- `@return` — describe the return value and its type/class.
- `@examples` — at minimum one runnable example. Wrap in `\dontrun{}` only when the example genuinely can't run during `R CMD check`.

**Conditional tags:**

- `@export` — for any function intended to be user-facing. In a package with a pkgdown site, add each new user-facing topic to `_pkgdown.yml` as well, or it is documented but unreachable from the reference index (`pkgdown::check_pkgdown()` catches the omission).
- `@importFrom pkg fun` — prefer over `@import pkg`; list only what's used.
- `@seealso` — link related functions with `\code{\link{fn}}`.
- `@note` — for important caveats or edge cases.
- `@section Title:` — for additional structured sections.
- `@noRd` — for internal helpers that shouldn't surface in docs. Internal functions get no user-facing documentation topic at all.

**Style:**

- Wrap roxygen comment lines at 80 characters.
- Sentence case; end descriptions with a period.
- Keep `@param` and `@return` descriptions to one line where possible.
- Document every parameter that exists.
- Internal (non-exported) functions still need at minimum `@title`, `@param`, `@return`, plus `@keywords internal`.

```r
#' Trim values above a threshold.
#'
#' Returns the subset of `x` strictly greater than `threshold`. Used in
#' calibration to drop low-flow observations before fitting.
#'
#' @param x Numeric vector.
#' @param threshold Numeric scalar; default 0.
#' @return Numeric vector of values exceeding `threshold`.
#' @examples
#' trim_above(c(-1, 0, 1, 2), threshold = 0)
#' @export
trim_above <- function(x, threshold = 0) {
  x[x > threshold]
}
```

## Pipe usage


- **One pipe segment per line** when chaining more than two steps.
- **Don't pipe into `assign()`, `<-`, or control flow.** The pipe is for value transformation; capture the result with `<-` after the chain ends.
- **Don't pipe into a function whose first argument isn't the data.** Use the underscore placeholder `_` (R ≥ 4.2) or rewrite the call.
- **Avoid pipes when one call is sufficient.** `mean(x)` is clearer than `x |> mean()`.

## Comments


- **Why, not what.** Comments explain context the code can't: hidden constraints, performance reasons, references to issues or papers.
- **No commented-out code.** Delete it. Git remembers.
- **No trailing-line comments** longer than a few words. Put longer notes on their own line above the code.
- **TODO / FIXME / HACK** are fine but should be tied to an issue, ticket, or named follow-up.

---
