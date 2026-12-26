# R style, function design, and docs

Naming, formatting, signatures, roxygen2 blocks, pipe usage, comments, and error-message wording. Read while writing or reviewing the shape of R code, not its hazards (`hazards.md`).

Baseline: the [tidyverse style guide](https://style.tidyverse.org/). Local deviations are marked **(local)**; repository style and a committed formatter (`air`) take precedence over both. `air format` settles whitespace and line breaks mechanically; the rules below cover what a formatter cannot decide.

## Files

- **Names:** lowercase `kebab-case.R` **(local; tidyverse allows `-` or `_`)**. Machine-readable, descriptive, never differing only by case. Test files mirror sources: `test-<topic>.R` matches `R/<topic>.R`.
- **Ordered scripts** start with zero-padded numbers (`01-load.R`, `02-fit.R`); renumber rather than add `02a`. Dates in names use ISO 8601. No `final`, `v2`, or `new` in names; Git holds history.
- **One topic per file.** Mark sections with `# Load data ----` comments.
- **Scripts load all packages together at the top**; no scattered `library()` calls, no reliance on `.Rprofile`. Package code never calls `library()`; use the namespace.
- **UTF-8 only**, no BOM. Newline at end of file. No trailing whitespace.

## Naming

- **snake_case** for functions, variables, arguments, and column names. No dots in names; they read as S3 methods (`model_fit`, not `model.fit`).
- **PascalCase** for S4 / R6 / S7 class names **(local)**. **SCREAMING_SNAKE** for genuine constants, sparingly **(local)**.
- **Functions are verbs, variables are nouns:** `add_row()`, not `row_adder()`.
- **Booleans read as predicates:** `is_valid`, `has_remainder`, `should_retry`.
- **Say what the value represents**, not its storage (`x_int`, `df_data`). Don't encode data in names (`model_2018`, `model_2019`); use a list or data frame.
- **Don't shadow common names:** `T`, `F`, `c`, `mean`, `df`, `data`.

## Syntax

- **2-space indent**, no tabs. **80-character lines.**
- **`<-` for assignment**; `=` only for argument binding. Never `->` **(local; tidyverse tolerates it at the end of a pipe)**. No assignment inside calls or conditions, except `capture.output(x <- f())`.
- **One statement per line;** never `;`.
- **Double quotes.** Single quotes only when the text contains double quotes and no single quotes.
- **`TRUE` / `FALSE`**, never `T` / `F`.
- **Spacing:** space after commas, never before (`x[, 1]`). Spaces around most infix operators (`x + y`, `a == b`, `<-`). No spaces around high-precedence operators: `x^2`, `df$z`, `1:n`, `pkg::fn`, `x[1]`, unary `-x`, `!!x`, simple one-sided formulas `~foo` (complex ones spaced: `~ .x + .y`). Embrace with inner spaces: `{{ by }}`. No space inside call parens; a space before `(` only after `if`, `for`, `while`, and after `function(...)`: `function(x) {`.
- **Calls:** name arguments that override defaults and never rely on partial matching (`rep(1:2, times = 3)`, not `rep(1:2, t = 3)`). Leave the primary data arguments unnamed. A call that exceeds the line goes one argument per line, with the closing `)` on its own line.
- **Braces:** `{` ends its line; `}` starts its own line; `} else {` on one line. Empty body: `{}`.
- **Vertical space:** blank line between top-level definitions; no blank lines at the start or end of a function body.

### Control flow

- **Brace loop bodies and multi-line `if`.** A one-line `if` without braces is only for a side-effect-free value: `size <- if (x > 10) "big" else "small"`.
- **`return()`, `stop()`, `break`, `next` go in braces:** `if (y < 0) { stop(...) }`, not `if (y < 0) stop(...)`.
- **No implicit coercion in conditions:** `if (length(x) > 0)`, not `if (length(x))`. Use `&&` / `||` in `if`, never `&` / `|`. `ifelse()` is not `if`: it is vectorised and evaluates both branches.
- **`switch()`:** named cases, one per line unless all fit on one; fall-through written `a = ,`; end with an error for unknown values unless the input was already validated.

```r
do_thing <- function(x, threshold = 0) {
  stopifnot(is.numeric(x))
  if (length(x) == 0L) {
    return(numeric())
  }
  x[x > threshold]
}
```

## Function design

- **Single responsibility.** A function does one thing the name describes. If you can't name it precisely, it's doing too much.
- **Argument order:** the data the function operates on first (so it works downstream of `|>`), then other required arguments, then optional arguments with defaults. Required arguments take no default.
- **Long signatures** put each argument on its own line, in one of two forms:

  ```r
  # Single indent: `)` and `{` on their own line.
  long_function_name <- function(
    a = "a long argument",
    b = "another argument"
  ) {
    ...
  }

  # Hanging indent: arguments aligned with `(`.
  long_function_name <- function(a = "a long argument",
                                 b = "another argument") {
    ...
  }
  ```

  Never indent arguments to the body's level. If one argument won't fit on a line, rework it.
- **Return implicitly.** `return()` only for early returns (guard clauses), on its own line inside braces.
- **Side-effect functions** carry an obvious name (`save_*`, `set_*`, `write_*`) and return their first argument with `invisible()` so they stay pipeable. Functions that compute do not write files, set options, `assign()` globally, or `cat()` / `message()`.
- **Anonymous functions:** `\(x)` for short one-liners passed as arguments; `function(x) { ... }` for anything multi-line. No `\()` for named functions, no `\()` as a pipe step, no `~ .x` formula lambdas. Use informative argument names.
- **Validate at boundaries** with `stopifnot()` or an explicit condition at the top of the function, for assumptions not obvious from the type.

## Error messages

- **Problem statement first**, short, sentence case, full stop. Use **"must"** when the expectation is known (`` `x` must be a numeric vector, not a character vector. ``); **"can't"** when it is not (`` Can't find column `flow` in `data`. ``).
- **Details as bullets:** `x` for the problem, `i` for context; show the offending name, location, or value. Blame an argument only when the source is clear. List at most five problems, then "... and N more."
- **Hints** go last as an `i` bullet ending in `?`, only for common, unambiguous mistakes.
- **Backtick argument names;** say "column", not "variable". No manual line breaks.
- **Tooling:** `cli::cli_abort()` when cli is already a dependency (bullets, `{.arg x}` markup, `call =` for the user-facing caller). Otherwise `stop(..., call. = FALSE)` with the same wording; don't add cli only for messages.

```r
cli::cli_abort(c(
  "{.arg x} must be a numeric vector, not {.obj_type_friendly {x}}.",
  "i" = "Convert with {.fn as.numeric} first?"
))
```

## Roxygen2 documentation

Document exported functions, classes, and datasets with roxygen2 markdown (`Roxygen: list(markdown = TRUE)`).

**Structure:**

- **Title:** the first line; sentence case, **no** trailing full stop. No explicit `@title`.
- **Description:** the paragraph after the title. Use an explicit `@description` only for multiple paragraphs or lists. Extended material goes in `@details`.
- **`@param name Description.`** for every argument: capital first word, full stop, expected type or class stated in the prose. Indent continuation lines by two spaces. Reuse shared text with `@inheritParams other_fn` instead of copying it.
- **`@return`** as a sentence naming the type/class and shape.
- **`@examples`:** at least one runnable example. `\dontrun{}` only when it genuinely can't run during `R CMD check`; prefer `@examplesIf` for conditional examples.

**Conditional tags:**

- `@export` for user-facing objects. In a package with a pkgdown site, also add each new topic to `_pkgdown.yml`, or it is unreachable from the reference index (`pkgdown::check_pkgdown()` catches it).
- `@importFrom pkg fun` over `@import pkg`; list only what's used.
- `@seealso` with markdown links: `[fn()]`, `[pkg::fn()]`. Link only a function's first mention per topic.
- `@section Title:` for structured sections, with blank `#'` lines around it.
- **Internal helpers** get `@noRd` (no topic generated); a short comment on purpose and inputs is enough. Use `@keywords internal` only for a topic that must exist but stay out of the index.

**Formatting:**

- Exactly one space after `#'`. Wrap at 80 characters.
- Backtick code, argument names, values, and classes. Don't capitalise function or package names.
- Sentence case for titles, bullets, and argument descriptions; end bullets and descriptions with a full stop, even short ones.

```r
#' Trim values above a threshold
#'
#' Returns the subset of `x` strictly greater than `threshold`. Used in
#' calibration to drop low-flow observations before fitting.
#'
#' @param x A numeric vector.
#' @param threshold A numeric scalar. Values at or below it are dropped.
#' @return A numeric vector of the values in `x` exceeding `threshold`.
#' @examples
#' trim_above(c(-1, 0, 1, 2), threshold = 0)
#' @export
trim_above <- function(x, threshold = 0) {
  x[x > threshold]
}
```

## Pipes

- **Base `|>`, not `%>%`**, unless the touched file already uses `%>%`. Use the `_` placeholder (`x = _`, R ≥ 4.2) for a non-first argument.
- **Use a pipe for a sequence of steps on one object.** Don't pipe when combining several objects or when an intermediate result deserves a name. `mean(x)` beats `x |> mean()`.
- **Layout:** space before `|>`, newline after it, continuation lines indented two spaces. A two-step pipe may stay on one line; longer chains get one step per line.
- **Assign before the chain** (`result <- x |>` or name on the line above); never pipe into `assign()`, `<-`, `->`, or control flow.

```r
flows <- gauges |>
  filter(!is.na(discharge)) |>
  summarise(
    q_mean = mean(discharge),
    q_p05 = quantile(discharge, 0.05),
    .by = station
  )
```

## Comments

- **`# ` then sentence case.** End with a full stop only when the comment has two or more sentences.
- **Why, not what.** Record context the code can't show: constraints, analysis decisions, performance reasons, references to issues or papers. Rewrite unclear code instead of explaining it.
- **No commented-out code.** Delete it; Git remembers.
- **Short trailing comments only**; longer notes go on their own line above the code.
- **TODO / FIXME** name an issue, ticket, or follow-up.
- If comments outnumber code in an analysis script, move it to Quarto or R Markdown.
