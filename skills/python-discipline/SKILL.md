---
name: python-discipline
description: >
  Use when implementing, debugging, refactoring, reviewing, documenting,
  testing, or optimizing Python code.
  Trigger when fixing pytest, ruff, mypy, imports, APIs, errors, types,
  performance, or numerical behavior.
  Invoke when a Python diff needs correctness and simplicity review.
theme: software
version: v0.10.0
---

# Python Discipline

## Scope

Cross-project Python coding discipline for implementation, review, tests, docs, and validation. Apply it after repo instructions and local style; it governs code choices, not project layout or domain-specific geospatial rules.

## Non-Goals

- Use `project-system` for repository layout, scaffolding, and substantial dependent implementation or resume.
- Use `python-geospatial` for CRS, raster/vector, NetCDF/Zarr, and gridded climate data rules.
- Use `testing-policy` for the check budget — whether a test is warranted at all, how many, and which of the available checks to run. This skill describes those checks and what a good test asserts; it never decides how much.
- Use `software-documentation` when the primary deliverable is prose or reference documentation rather than Python behavior.

## Design stance

Default to **prototype-first** unless the user explicitly requests an **API-focused** approach.

Prototype-first means:

- optimize for clarity, directness, inspectability, and speed of iteration
- prefer flat inputs, simple function signatures, transparent control flow
- prefer direct parameter passing over nested config objects or `**kwargs` plumbing
- bias toward deleting, flattening, merging before adding abstractions
- keep only the minimum structure needed for the current workflow
- avoid generalized APIs, decorator stacks, factories, registries, abstract base classes for hypothetical reuse

Switch to API-focused only when the task explicitly concerns stable public interfaces, packaging, deployment, release, or multi-user reuse. Do not infer PyPI-grade standards unless the task explicitly concerns release, distribution, or interface stability.

Prototype-first affects architecture choice — not correctness, error hygiene, or numerical care.

---

## Invariants

These hold whether or not `references/hazards.md` is loaded; it carries the reasoning and the safe forms.

- **Never silently drop columns, rows, fields, or returned values.** Handle `None`, empty collections, and boundary cases explicitly.
- **Seed stochastic code explicitly** — `random.seed(seed)`, `numpy.random.default_rng(seed)`. Never the legacy global `np.random.seed`. Behavior stays deterministic unless randomness was requested.
- **Handle `NaN` and `inf` intentionally.** Never treat NumPy's default propagation, or an aggregation's silent drop, as a contract.
- **No bare `except:`, and never `except Exception: pass`.** Catch the specific exception; re-raise or log.
- **No mutable default arguments.** Use `None` and initialize inside.
- **State the reason and expected effect whenever numerical behavior changes.**

## Change discipline

- **Minimal diff.** Touch only what is necessary. No style-only reformats, renames, or file moves.
- **Public API stability by default.** Do not change exported function names, arguments, defaults, return types, or class signatures unless explicitly instructed.
- **Prototype-first exception.** If the user explicitly says backward compatibility is not needed, remove compatibility layers, legacy wrappers, and unnecessary API-preservation scaffolding rather than preserving them.
- **No silent behavior changes.** Any change to user-visible outputs, warnings, errors, or messages must be documented in the final summary.

## Required workflow

Apply write steps only within the assigned mode: review inspects and reports; test-only work changes tests and permitted fixtures, not production code. Formatting and generated-artifact updates respect the same boundary. Take the mode from what the request authorizes: a question, a concern, or a request to look at code is review, and a request to change, fix, or add is implementation. When it is unclear whether edits are wanted, review and ask before editing.

1. **Read first.** Open the narrowest relevant set of files: implementation, tests, `pyproject.toml`, `__init__.py` if module-boundary changes are likely.
2. **Determine the design stance.** Decide whether the task is prototype-first or explicitly API-focused.
3. **Load what the change touches.** `references/style-and-docs.md` before writing or restyling code; `references/hazards.md` before touching data handling, numerics, exception paths, or a hook script; `references/python-validation.md` when a test is on the budget.
4. **Inspect before rewriting.** Identify which parts contain substantive logic and which are wrappers, restructuring layers, validation plumbing, or dead weight.
5. **Smallest safe fix.** Prefer the narrowest change that solves the problem. Avoid broad rewrites unless requested.
6. **Simplify first.** Before adding a new layer, ask: can something be deleted? can nested inputs be flattened? can thin wrappers be merged or removed? can direct parameter passing replace a config object?
7. **Stay locally consistent.** If a file follows a different convention throughout, follow the file; never reformat untouched code as a side effect of another change.
8. **Update co-artifacts.** If behavior or assumptions change, update tests. If a public signature changes, update docstrings and any sample code in docs.
9. **Validate before concluding.** Do not mark the task done until validation passes or was explicitly skipped with reason.

## Verification

Select relevant checks with `testing-policy` and repository requirements, including affected consumers outside touched files: compile or import each touched module, run matching `pytest` files, and run the project's configured type check and lint. `references/python-validation.md` § Available Checks gives the commands. These are available techniques, not a mandatory sequence; reuse valid results and report the checks performed and material limitations.

If validation fails, diagnose the failure and repair only within the assigned write scope. Otherwise, report the defect, supporting evidence, and next owner. A valid test exposing a production defect is useful evidence, not a passing check or authority to repair production code.

Always state skipped validation and residual risk in the final response.

## Output

- Summarize touched Python behavior, validation commands, failures fixed, skipped checks, and remaining risk.
- Flag public API changes, changed outputs, warnings, errors, or numerical behavior explicitly.
- Report unresolved design or quality questions to the commissioning agent or user in the final report rather than hiding them in implementation notes.

---

## Review criteria

When reviewing or refactoring, evaluate against:

- correctness
- type-hint completeness and accuracy
- numerical stability
- unnecessary abstraction
- hidden assumptions
- API complexity relative to current task needs
- maintainability for the current project stage

For message tables and for scripts over an enumerated set of files, symbols, or tokens, apply the two review checks in `references/python-validation.md` § Review checks.

Flag: accidental complexity · dead layers · weak naming · mismatched abstractions · fragile argument plumbing · `**kwargs` blackholes · unverified assumptions · over-decorated functions · premature `ABCMeta` / `Protocol` use.

For refactor proposals, default to the simplest correct design — not the most "pythonic" or most decorated.

---

## References

- Writing, restyling or reviewing code shape: `references/style-and-docs.md`
- Writing anything with data, numerics, dependencies, exception handling, performance limits, or a hook script: `references/hazards.md`
- Diagnosing a failure, choosing a validation command, writing an authorized test, or reviewing message tables and enumerated sets: `references/python-validation.md`

For project layout and packaging conventions, consult the `project-system` skill's references; for environment management, use `pixi-env` (pixi-managed repositories) and `scientific-workflows`.
