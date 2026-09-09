# R hazards

Patterns that fail silently or damage data, plus namespace and S3 discipline. The one-line invariants in `SKILL.md` are the load-bearing subset; this file carries the full rules and their reasoning.

## Code patterns to avoid


- **No `library()` / `require()`** inside `R/` package code. Use `pkg::fun()` or `@importFrom`.
- **No blanket `@import pkg`.** Import only what is used.
- **No purrr / FP rewrites.** Use explicit `for` loops and base R idioms unless the file already uses a different convention.
- **No `sapply()` when output shape matters.** Use `vapply()`.
- **No bare `try()`.** Use `tryCatch()` with specific condition classes.
- **No `any` types disguised as flexibility.** Validate inputs at function boundaries.
- **No NSE** unless the codebase already uses it for that API.

## Dependencies


- **No new dependencies** unless necessary and justified.
- Do not require `Suggests` packages at runtime.
- If a new dependency is unavoidable, guard with `requireNamespace()` and justify it in the summary.

## Data integrity


- Never silently drop columns, rows, or fields.
- Handle `NA`, `NaN`, `Inf` intentionally — never rely on accidental propagation.
- Use explicit seeds for stochastic code unless the user explicitly requests random behavior.
- Preserve deterministic behavior; control randomness with seeds.

## Numerical safety


- Make assumptions explicit when thresholds, scaling, normalization, aggregation, or interpolation are involved.
- For division by zero, undefined baselines, or empty denominators, choose conservative, documented behavior.
- Track units and dimensions where applicable; enforce dimensional consistency.
- Prefer numerically stable formulations over cleverness.
- When numerical behavior changes, state the reason and expected effect.

---

## Error handling


| Severity | Function | Use case |
|---|---|---|
| Fatal | `stop()` / `rlang::abort()` | Unrecoverable; execution must halt |
| Recoverable | `warning()` | Something is wrong but execution can continue |
| Diagnostic | `message()` | Progress / info only; never for results |

- Use `tryCatch()` with specific condition classes.
- Scope handlers to the narrowest operation possible.
- Match on condition **class**, not message text.
- Do not add elaborate condition frameworks unless the current task requires them.

---

## NAMESPACE hygiene


- Never call `library()` or `require()` inside package code under `R/`.
- Use `@importFrom pkg fun` for repeated calls; use `pkg::fun()` for one-offs.
- After any `NAMESPACE`-relevant change, run `devtools::document()` and verify the result.
- Never hand-edit `NAMESPACE`.
- When removing a dependency, search `R/` and `tests/` for stale `::` calls and `@importFrom` directives.

## S3 method discipline


- Name methods `generic.class`. Avoid dots in class names where they create dispatch ambiguity.
- Register methods via `@export` or explicit `S3method()`.
- Method formals must match the generic exactly, including `...` where required.
- Assign class in the constructor using `structure()` or `class<-`.
- For user-facing classes, provide at minimum a `print` method when appropriate.

## Performance checklist


- Avoid quadratic loops on time-series or large vectors unless unavoidable; justify if complexity is inherently `O(n²)`.
- Preallocate vectors and matrices in loops.
- Do not repeatedly `rbind()` / `cbind()` inside loops when avoidable.
- Subset large objects once and reuse them to avoid unnecessary copies.
- Prefer `for` loops when they improve clarity and control.

---
