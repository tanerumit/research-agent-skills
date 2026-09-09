---
name: python-discipline
description: >
  Use when implementing, debugging, refactoring, reviewing, documenting,
  testing, or optimizing Python code.
  Trigger when fixing pytest, ruff, mypy, imports, APIs, errors, types,
  performance, or numerical behavior.
  Invoke when a Python diff needs correctness and simplicity review.
theme: python
version: v0.5.0
---

# Python Discipline

## Scope

Cross-project Python coding discipline for implementation, review, tests, docs, and validation. Apply it after repo instructions and local style; it governs code choices, not project layout or domain-specific geospatial rules.

## Non-Goals

- Use `project-system` for repository layout, package scaffolding, or where-file-belongs decisions.
- Use `python-geospatial` for CRS, raster/vector, NetCDF/Zarr, and gridded climate data rules.
- Use `testing-policy` for the check budget — whether a test is warranted at all, how many, and how far down the validation ladder to run. This skill defines what the ladder *is* and what a good test asserts; it never decides how much.
- Use a documentation skill when the primary deliverable is prose or reference documentation rather than Python behavior.
- Use a role when the task is delegation through a specialized agent rather than direct Python guidance; the role/skill boundary is whether the work needs an agent persona or a coding rulebook.

Operational skill for all Python code work in Ümit's portfolio. Sibling to `r-discipline`. Repo-specific rules in `AGENTS.md` or `CLAUDE.md` always apply on top.

Stay locally consistent with the touched file. If a file follows a different convention throughout, follow the file — never reformat untouched code as a side effect of another change.

## When to use

- Implement, refactor, or debug Python functions, modules, or scripts.
- Fix failing `pytest` tests or write new tests for changed behavior.
- Improve performance through vectorization, streaming, or algorithmic simplification.
- Update docstrings or type hints.
- Resolve `ruff` / `mypy` issues, packaging warnings, or import-graph problems.
- Review a Python diff for correctness, contract drift, or unnecessary complexity.

## Operating mode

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

1. **Read first.** Open the narrowest relevant set of files: implementation, tests, `pyproject.toml`, `__init__.py` if module-boundary changes are likely.
2. **Determine the mode.** Decide whether the task is prototype-first or explicitly API-focused.
3. **Load what the change touches.** `references/style-and-docs.md` before writing or restyling code; `references/hazards.md` before touching data handling, numerics, or exception paths; `references/python-validation.md` when a test is on the budget.
4. **Inspect before rewriting.** Identify which parts contain substantive logic and which are wrappers, restructuring layers, validation plumbing, or dead weight.
5. **Smallest safe fix.** Prefer the narrowest change that solves the problem. Avoid broad rewrites unless requested.
6. **Simplify first.** Before adding a new layer, ask: can something be deleted? can nested inputs be flattened? can thin wrappers be merged or removed? can direct parameter passing replace a config object?
7. **Stay locally consistent.**
8. **Update co-artifacts.** If behavior or assumptions change, update tests. If a public signature changes, update docstrings and any sample code in docs.
9. **Validate before concluding.** Do not mark the task done until validation passes or was explicitly skipped with reason.

## Verification

Run the steps `testing-policy`'s resolved scope authorizes, and report results. At `rapid` — the default — run them against the **touched files only**, and count the whole invocation as that scope's one check command. At `release`, run them repository-wide. This ladder defines *what* to run; it does not decide *how far*.

1. **Parse / import check** — every touched module:

   ```bash
   python -m py_compile <touched_file>.py
   ```

2. **Unit tests** — if a matching test file exists:

   ```bash
   pytest <test_path> -x -q
   ```

3. **Type check** — if the project uses `mypy` or `pyright`:

   ```bash
   mypy <touched_file>.py
   ```

4. **Lint** — if the project uses `ruff`:

   ```bash
   ruff check <touched_file>.py
   ```

If a validation step fails, fix it before concluding, unless the user explicitly asked for analysis only.

Always state skipped validation and residual risk in the final response.

## Output

- Summarize touched Python behavior, validation commands, failures fixed, skipped checks, and remaining risk.
- Flag public API changes, changed outputs, warnings, errors, or numerical behavior explicitly.
- Hand off unresolved design or quality questions to code review rather than hiding them in implementation notes.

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

Flag: accidental complexity · dead layers · weak naming · mismatched abstractions · fragile argument plumbing · `**kwargs` blackholes · unverified assumptions · over-decorated functions · premature `ABCMeta` / `Protocol` use.

For a table that maps conditions to user-facing messages, check that its test is parametrized over the table rather than over hand-picked rows — an unreachable row is invisible to every gate, because the coarse check that shadows it is itself correct (`references/python-validation.md` § Testing guidance).

For refactor proposals, default to the simplest correct design — not the most "pythonic" or most decorated.

---

## References

- `references/style-and-docs.md` — naming, formatting, signatures, imports, docstrings, comments. Read while writing or reviewing code shape.
- `references/hazards.md` — patterns that fail silently, dependency rules, data integrity, numerical safety, error handling, agent runtime hooks, performance. Read before writing anything with data, numerics, exception handling, or a hook script.
- `references/python-validation.md` — the validation command map, what a good test asserts once `testing-policy` has authorized one, and automated-enforcement defaults.

For cross-project conventions (project layout, packaging, environment management), consult the `project-system` skill's references.
