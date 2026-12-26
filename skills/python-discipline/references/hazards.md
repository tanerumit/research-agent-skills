# Python hazards

Patterns that fail silently or damage data, and the safe forms to use instead. The one-line invariants in `SKILL.md` are the load-bearing subset; this file carries the full rules and their reasoning.

## Code patterns to avoid


- **Avoid standard-library names for scripts and modules, including scratch scripts** (for example, `inspect.py` or `typing.py`). The script directory can precede the standard library on `sys.path`, causing unrelated imports to load the local file. Choose a descriptive name such as `inspect_results.py`; after a collision, verify the imported module's `__file__` in a fresh process.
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
- **Avoid overlapping `redirect_stdout` or `redirect_stderr` contexts across threads or async tasks.** They replace process-wide streams; out-of-order exits can leak output and leave the wrong stream installed. Prefer explicit output sinks, subprocess capture, or one shared proxy with task-local routing and managed lifetimes. Thread-local routing alone does not make replacing `sys.stdout` safe. When changing concurrent capture, exercise overlapping lifetimes with the first entrant exiting first; verify filtering, unrelated output, and restoration of the original streams. Single-task tests miss this race.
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
- **Resolve reserved output paths before comparing them.** For immutable manifests and other protected filenames, compare resolved targets using platform path equality; lexical checks miss Windows case aliases and internal symlinks. For portable artifact names, reject trailing dots/spaces and Windows device names before writing. Confine the ready marker itself before reading it, as well as its referenced payloads. Test case and symlink aliases, nonportable spellings, and an external marker symlink; a refusal must preserve existing bytes.
- **Compare JSON values by JSON type when validating aliases or cross-language agreement.** Python container equality treats `True` as `1` and `False` as `0`, including inside nested lists and dictionaries. Compare recursively, distinguishing booleans from numbers while preserving the contract's numeric equivalence (for example, `1` and `1.0`). Include a nested boolean-versus-number regression case; do not rely on plain dictionary equality.
- **Preserve line endings when rewriting a text file in place.** Text mode translates `\n` to `os.linesep` on write, so on Windows `open(p, "w")` converts every line of an LF file to CRLF, and `Path.write_text` does the same unless given `newline=`. Nothing fails; the diff or Git's CRLF warning is the only signal. Read and write with `open(p, encoding="utf-8", newline="")` so the existing endings round-trip, or pass `newline="\n"` when the file is required to be LF.
- **Fold line endings and key paths as POSIX in a production digest of checkout text.** When code, configuration, catalog or style files that Git treats as `text` feed a digest deciding identity, reuse, staleness, refusal or a workflow rerun parameter, hash the bytes with CRLF and then bare CR folded to LF, and key any path map with `PurePath.as_posix()`. A raw-byte digest or a `str(path)` key encodes the checkout instead of the content: CRLF on Windows, LF on Linux, either after a tool rewrites one file. One commit then re-keys, recomputes or refuses per clone, with no error. Keep raw bytes for binary data and for integrity checks of files the program wrote itself. Switching an existing digest changes it once: state what re-keys or reruns, or accept the earlier digest for unchanged content. For tests that freeze a file's hash, see `python-validation.md` § Testing guidance.
- Use explicit seeds for stochastic code: `random.seed(seed)` for stdlib, `numpy.random.default_rng(seed)` for NumPy. **Do not use** the legacy global `np.random.seed`.
- Preserve deterministic behavior unless the user explicitly requests random behavior.

## Windows temporary directories

- **Distinguish path access from directory-creation permissions.** For a sandboxed Python `PermissionError`, compare fresh directories created with ordinary `mkdir()` and `mkdir(mode=0o700)` under the same permitted parent and process token; check writes inside both. On Windows, private-mode creation can succeed while its ACL prevents subsequent sandbox access. Relocating pytest with `--basetemp` alone does not resolve that case. Scope any inherited-permission workaround to disposable tool-owned directories; preserve isolation between runs, bound the retention of per-run roots (`project-system`'s disposable-state policy), and verify child directories too. Do not globally patch filesystem APIs or relax workspace ACLs.

- **Investigate busy waits in temporary-directory creation before extending timeouts.** On Windows, `tempfile.mkdtemp()` can retry `PermissionError` while its parent appears writable, so cache-permission failures may look like CPU-heavy computation without a traceback. Capture the affected process stack (see [Concurrency diagnostics](#concurrency-diagnostics)); if it repeats in `mkdtemp`, inspect the library cache parent and process token. Probe directory creation there before rerunning. Use an authorized writable cache or normal permissions when required; relocating pytest scratch alone does not relocate library caches.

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

### Concurrency diagnostics

- **Verify that hang diagnostics capture the main thread of the affected process.** `faulthandler` limits a dump to 100 threads and 100 frames; an all-thread dump can omit the main thread. For processes with many threads, pair its C watchdog with `sys._current_frames()` snapshots that print `threading.main_thread().ident` first, then every captured thread. Record the PID, timestamp, thread names and captured thread count; verify coverage before relying on the dump. Report truncation and missing threads. The Python snapshot monitor requires the GIL, so retain the C watchdog for hangs that prevent it from running. See [Python's documented limits](../bibliography.md#^python-faulthandler).

### Agent runtime hooks

Implement the commissioning runtime adapter's event, payload, tool-name, response, and failure contract. For Brain-managed hooks, `agent-system` owns that contract; Python owns the body implementation.

- Validate decoded payload types before field access. Exercise empty input, malformed JSON, a wrong-shaped value such as `[]`, and relevant internal errors against the specified failure policy; do not infer allow or deny from Python exception handling alone.
- Match the tools and emit the response shapes required by the supported runtime contract. Derive test cases from its registrations and consumers rather than maintaining a second runtime-name catalog here.
- Tokenize each candidate input string separately. Joining fields before `shlex.split` can form a bypass pattern across unrelated values and produce a spurious deny.

---

## Performance checklist


- Avoid repeated list appends in tight loops when a list comprehension or generator suffices.
- Prefer `dict` / `set` lookups over linear scans for membership testing.
- Avoid loading entire large files into memory when streaming/chunked reads work — use generators or iterate over file objects.
- Preallocate `numpy` arrays when shape is known. Avoid `np.append` in loops; build a list and `np.array(...)` once at the end.
- Use `vectorized` NumPy / pandas operations over Python-level loops where the operation maps cleanly.
- Profile before optimizing — `cProfile`, `time.perf_counter`, or `line_profiler`. Don't speculate.

---
