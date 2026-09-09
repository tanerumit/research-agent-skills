# Python hazards

Patterns that fail silently or damage data, and the safe forms to use instead. The one-line invariants in `SKILL.md` are the load-bearing subset; this file carries the full rules and their reasoning.

## Code patterns to avoid


- **No wildcard imports** (`from x import *`).
- **No mutable default arguments.**
- **No bare `except:`.** Catch specific exceptions. `except Exception` is the broadest acceptable catch.
- **No `except Exception:` followed by `pass`.** Re-raise or log; never silently swallow.
- **No `import *` re-exports** in `__init__.py`. Use explicit `__all__`.
- **No `eval()` / `exec()`** unless the task is deliberately about code generation and the input is trusted.
- **No `globals()` / `locals()` mutation** for normal control flow.
- **No module-level constant assembled from other module-level constants**, wherever the inputs are meant to be adjustable. `RC = {"size": FONT_SIZE}` snapshots `FONT_SIZE` at import, so anything that overrides it later — `monkeypatch.setattr`, a config layer, a CLI tuning tool — sets the input and changes nothing. Nothing raises; the code just keeps using the stale value, which makes it read as a knob that does not work. Derive it in a function instead, so it reads the current value when called:

  ```python
  FONT_SIZE = 8.0

  RC = {"size": FONT_SIZE}          # frozen at import — overrides are lost
  def _rc(): return {"size": FONT_SIZE}   # reads the current value
  ```

  A plain unit conversion of a constant nobody overrides (`WIDTH_IN = WIDTH_MM / 25.4`) is fine — the rule bites only where the inputs are tunable.
- **No string concatenation in loops** when an `f-string` or `"".join(...)` works.
- **No relying on dict insertion order** for correctness in code that must run on Python < 3.7 (almost never relevant; flag if the project pins ancient Python).

## Dependencies


- **Standard library first.** Reach for stdlib (`pathlib`, `dataclasses`, `itertools`, `functools`, `collections`, `typing`) before adding a third-party dep.
- **No new dependencies** unless necessary and justified.
- **Pin major.minor** for load-bearing third-party deps in `pyproject.toml`. Lock files (`uv.lock`, `pixi.lock`, `poetry.lock`) are committed.
- **Optional deps go in extras** (`[project.optional-dependencies]`) and are guarded with `try` / `ImportError` at the import site.

## Data integrity


- Never silently drop columns, rows, fields, or returned values.
- Handle `None`, empty collections, and edge cases explicitly.
- Use explicit seeds for stochastic code: `random.seed(seed)` for stdlib, `numpy.random.default_rng(seed)` for NumPy. **Do not use** the legacy global `np.random.seed`.
- Preserve deterministic behavior unless the user explicitly requests random behavior.

## Numerical safety


- Make assumptions explicit when thresholds, scaling, normalization, aggregation, or interpolation are involved.
- For division by zero, undefined baselines, or empty denominators, choose conservative, documented behavior. Don't rely on NumPy's default `nan`/`inf` propagation as a hidden contract.
- Track units and dimensions where applicable; enforce dimensional consistency.
- Prefer numerically stable formulations over cleverness (`np.log1p` over `log(1+x)`, `scipy.special.logsumexp` over manual sum-of-exps).
- Handle `NaN` and `inf` intentionally — `np.isnan`, `np.isfinite`. Never assume an aggregation drops them.
- When numerical behavior changes, state the reason and expected effect.

---

## Error handling


| Severity | Pattern | Use case |
|---|---|---|
| Fatal | `raise ValueError(...)` / `raise TypeError(...)` / custom subclass | Unrecoverable; calling code should propagate or handle deliberately |
| Recoverable | `warnings.warn(...)` | Something is suboptimal but execution can continue |
| Diagnostic | `logging.info(...)` / `logging.debug(...)` | Progress / info only; never for results |

- Raise **specific** exceptions with informative messages — state what was expected, what was received, and which argument failed.
- Prefer `ValueError`, `TypeError`, `KeyError`, `FileNotFoundError`, `RuntimeError` over generic `Exception`.
- **Keep `try` blocks narrow** — wrap only the operation that can fail. Broad `try` blocks hide bugs.
- **Custom exception classes** only when callers need to distinguish error types programmatically. Don't subclass for cosmetic naming.
- **Never use exceptions for normal control flow.** Check `if` before, don't `try` / `except` to test membership.

### Agent runtime hooks

A hook script (`PreToolUse`, `PostToolUse`, …) registered on more than one CLI agent runtime fails *silently*: a miss reads as "not triggered", never as an error.

- **Fail open on every path, not just the parse path.** After `json.load`, check `isinstance(data, dict)` before any `.get()`; a well-formed `[]` or bare string must exit 0. A crash on a `PreToolUse` hook is a hard block — the opposite of fail-open. Test the hook against `''`, `'not json'`, and `'[]'`.
- **Match `tool_name` lower-cased against the union of every runtime's spelling** — Claude `Bash`/`PowerShell`/`Edit`/`Write`, Codex `shell_command`/`apply_patch`, Copilot `bash`/`create`/`edit`/`str_replace_editor`. Include both `applypatch` and `apply_patch`: lower-casing the former does not yield the latter.
- **Emit the decision in every shape the runtimes read**, from one shared reason constant: the nested `hookSpecificOutput` block (Claude) and the top-level `permissionDecision` / `permissionDecisionReason` or `additionalContext` keys (Copilot).
- **Tokenize each candidate input string separately.** Joining fields before `shlex.split` lets a bypass pattern form across two unrelated values and produces a spurious deny.

---

## Performance checklist


- Avoid repeated list appends in tight loops when a list comprehension or generator suffices.
- Prefer `dict` / `set` lookups over linear scans for membership testing.
- Avoid loading entire large files into memory when streaming/chunked reads work — use generators or iterate over file objects.
- Preallocate `numpy` arrays when shape is known. Avoid `np.append` in loops; build a list and `np.array(...)` once at the end.
- Use `vectorized` NumPy / pandas operations over Python-level loops where the operation maps cleanly.
- Profile before optimizing — `cProfile`, `time.perf_counter`, or `line_profiler`. Don't speculate.

---
