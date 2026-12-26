# Python style, function design, and docs

Naming, formatting, signatures, imports, docstrings, and comments. Read while writing or reviewing the shape of Python code, not its hazards (`hazards.md`).

## Style baseline


- **snake_case** for functions, variables, modules, package names.
- **PascalCase** for class names.
- **SCREAMING_SNAKE** for genuinely constant module-level values, sparingly.
- **Files:** `snake_case.py` for scripts and importable modules alike.
- **4-space indent**, no tabs.
- **88-character line length** maximum (Black/Ruff default; raise to 100 only if the touched file already does).
- **Double quotes `"`** for strings (Black/Ruff default). Use single quotes only inside strings that already contain double quotes.
- **UTF-8 only**, no BOM. Newline at end of file. No trailing whitespace.
- **One statement per line.** Don't chain with `;`.
- **Explicit `is None`** checks, never `== None`. Same for `is True` / `is False` *only* when comparing to the singletons; otherwise use truthiness.
- **f-strings** over `.format()` or `%` formatting.
- **`pathlib.Path`** over `os.path` for path manipulation.

```python
def trim_above(values: list[float], threshold: float = 0.0) -> list[float]:
    if not values:
        return []
    return [v for v in values if v > threshold]
```

### Naming substance

- **Avoid suffix-as-type** (`x_int`, `df_data`). The name should say what the value represents, not what it stores.
- **Booleans read as predicates:** `is_valid`, `has_remainder`, `should_retry`. Not `valid`, `remainder_exists`.

---

## Function design


- **Single responsibility.** A function does one thing the name describes. If you can't name it precisely, it's doing too much.
- **Type hints on every signature.** Args and return. Use `from __future__ import annotations` if the project supports older Python and uses modern syntax (`list[int]`, `X | None`).
- **No mutable default arguments** (`def f(x=[])`). Use `None` and initialize inside the function.
- **Argument order:** required first, then important optional, then knobs with defaults. Required arguments take no default.
- **Validate at boundaries.** For functions exposed at module or package boundaries, raise specific exceptions on invalid input. Internal helpers can trust their callers.
- **One return path when feasible.** Early `return` is fine for guard clauses; avoid scattered returns deep in branches.
- **Avoid side effects in compute functions.** Functions that compute should not also write files, mutate globals, or `print()`. If a side effect is required, the function name should make that obvious (`save_*`, `write_*`, `set_*`).
- **Pure-data return.** Return the result; let the caller decide what to do with it. Don't `print()` from a pure function.

---

## Imports


- **Three groups, blank-line-separated:** standard library → third-party → local.
- Within each group, sort alphabetically (Ruff/isort default).
- **Explicit imports** when only one or two names are used: `from itertools import chain` over `import itertools`.
- **Module-level imports** at the top of the file. Inline imports only for: optional/heavy dependencies guarded by `try` / `ImportError`, or to break a circular import (and even then, fix the design instead).
- **Absolute imports** for clarity. Relative imports (`from . import x`) are acceptable for sibling modules within a package.
- **Path-loading a non-package module** (e.g. testing a `dev/scripts/` helper from `tests/` via `importlib.util.spec_from_file_location`): register the module in `sys.modules` **before** `exec_module` — `sys.modules[spec.name] = module; spec.loader.exec_module(module)`. Otherwise a `@dataclass` in that module fails at import with `AttributeError: 'NoneType' object has no attribute '__dict__'` (dataclasses resolve string annotations via `sys.modules[cls.__module__]`).

## Docstrings


Every public function, class, and module gets a docstring. Use **Google style** consistently.

**Required structure:**

- One-line summary in the first line, ending with a period.
- Blank line.
- Optional longer description (one paragraph).
- `Args:`, `Returns:`, `Raises:` sections for non-trivial functions.
- `Example:` section when the call pattern isn't obvious from the signature.

```python
def trim_above(values: list[float], threshold: float = 0.0) -> list[float]:
    """Trim values above a threshold.

    Returns the subset of `values` strictly greater than `threshold`. Used in
    calibration to drop low-flow observations before fitting.

    Args:
        values: Numeric values to filter.
        threshold: Lower bound (exclusive). Defaults to 0.0.

    Returns:
        List of values exceeding `threshold`.

    Example:
        >>> trim_above([-1.0, 0.0, 1.0, 2.0], threshold=0.0)
        [1.0, 2.0]
    """
    if not values:
        return []
    return [v for v in values if v > threshold]
```

- One-liner docstrings are acceptable for trivial functions where the type hints already document the contract.
- Internal helpers (`_leading_underscore`) still need a one-line docstring stating their purpose.
- In existing code that lacks hints or docstrings, add them to the functions you change and leave the rest; minimal diff outranks backfilling a file.
- Keep `Args:` and `Returns:` descriptions to one line where possible.

## Comments


- **Why, not what.** Comments explain context the code can't: hidden constraints, performance reasons, references to issues or papers.
- **No commented-out code.** Delete it. Git remembers.
- **No trailing-line comments** longer than a few words. Put longer notes on their own line above the code.
- **TODO / FIXME / HACK** are fine but should be tied to an issue, ticket, or named follow-up.

---
