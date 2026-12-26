# Python Validation

## Available Checks

Select from these with `testing-policy` and repository requirements; their presence is not a mandate to run every tool. Include relevant consumer tests even when their files are unchanged.

- Compile every touched Python module: `python -m py_compile <touched_file>.py`.
- Run matching pytest files when they exist: `pytest <test_path> -x -q`.
- Run configured type checks such as `mypy` or `pyright` when present: `mypy <touched_file>.py`.
- Run configured lint checks such as `ruff` when present: `ruff check <touched_file>.py`.

## Review checks

- **Message tables.** For a table that maps conditions to user-facing messages, check that its test is parametrized over the table, not over hand-picked rows. An unreachable row is invisible to every gate, because the coarse check that shadows it is itself correct (see § Testing guidance).
- **Enumerated sets.** For a script that operates on an enumerated set of files, symbols, or tokens, check that the set is derived from the code that emits or consumes them, not hand-listed, and that the derived set is asserted against the checker that will verify the result. A hand-written list and a checker that share a blind spot agree with each other, so the omitted case passes silently.

## Diagnosing a failure

Use the shortest investigation that isolates the cause; an obvious error needs no ceremony.

- **Confirm the symptom.** Reproduce the reported failure, not a nearby one, with the smallest practical trigger: an existing failing test first.
- **Probe to discriminate.** When several causes remain plausible, choose the probe whose outcomes differ between them, and change one thing at a time. Check data, dependencies, configuration, and the environment as causes, not only the code.
- **Check the actual failure.** A wrong result needs an expected value or an invariant; a clean exit or a matching error message does not establish the cause.
- **Stay in the assigned mode.** In review-only work, return the cause, the evidence, and the proposed repair without editing.
- **No reproduction means provisional.** A candidate fix that cannot be exercised is a hypothesis. State the observation or access that would settle it.
- **Intermittent failures.** Compare failure counts over repeated trials before and after the fix under similar conditions. One clean run proves nothing.
- **Slowdowns.** Measure before optimizing, on the same workload and environment, with repeated timings when they are noisy. Diagnose on a smaller case and verify on the original.
- **Clean up.** Remove temporary instrumentation and probes once the cause is established.

`testing-policy` decides whether the reproducing check becomes a permanent test.

Commands: `python -m pdb script.py` to step through an exception; `pytest -x -vv <test>` to narrow a failing test; `python -m cProfile -s cumtime script.py` to profile. Walk a traceback from the exception to the first frame in owned code, then inspect the inputs and state upstream of it.

## Report Surface

- State commands run and results.
- Flag skipped checks and residual risk.
- Call out public API changes, changed warnings/errors, and numerical behavior changes.

## Testing guidance


`testing-policy` selects the coverage needed. This section describes how to write useful tests; prefer existing coverage and add cases for meaningful uncovered behavior.

- Use **`pytest`** as the standard. `unittest.TestCase` only when the project already commits to it.
- Test **behavior**, not implementation trivia. Prefer public contracts over private helpers.
- Use **`@pytest.mark.parametrize`** for input/output tables. Don't write five near-identical test functions.
- Use **fixtures** for shared setup. Keep fixtures local to the test file unless multiple test files need them, then move to `conftest.py`.
- **Deterministic by default.** Explicit seeds for stochastic code; no timing-sensitive assertions; no environment-dependent paths.
- **Isolate only environment state that interferes with the test's contract.** For a subprocess operating on a fixture repository, inherited `GIT_DIR`, `GIT_INDEX_FILE`, or `GIT_WORK_TREE` can redirect Git to another repository. Remove interfering variables in a subprocess-specific `env` copy, or use a scoped `monkeypatch` fixture that restores them. Preserve variables being tested, including Python, proxy, and locale settings; avoid process-wide deletion at `conftest.py` import. Investigate environment contamination as one hypothesis for a hook-only failure, alongside candidate and invocation differences.
- Cover, **within the budget**: input validation; `None` / empty / boundary cases; return structure (type, length, keys); explicit error paths via `pytest.raises`. This is a menu of what a test can assert, not a quota to fill — one strong test beats four shallow ones.
- **Materialize the candidate the check claims to test.** Identify whether a fixture represents a named commit, the staged index, or the working tree. Git-object exports test the selected object, which may intentionally be historical; they do not automatically include pending changes. For a staged-change gate, use index content rather than unstaged working-tree edits. For a working-tree check, include its relevant additions, modifications, and deletions. Verify the fixture's resulting content and record the candidate source. Rebuild transformed outputs from that candidate; overlay only verbatim copies when an overlay is needed.
- **Verify lazy imports in a fresh process across relevant saved states.** When removing a dependency from startup or metadata checks, exercise the public entry point in a clean subprocess with imports of that dependency and its submodules blocked. Cover a new/uninitialized state and relevant retained/resumed states: reading existing records can reach imports absent from a first run. Assert that the dependency remains unloaded and that the downstream consumer still loads and validates it when needed. Warm-process tests and startup timing alone do not establish this boundary.
- Group tests by function or function family. One `test_*.py` per source module is the default.
- **A guard test asserts on the declaration, not on the file's text.** A test that pins a cross-file contract by checking a literal appears *somewhere* in a file — `assert "a/b.json" in path.read_text()` — is satisfied by a **comment**, including the comment that records the contract's removal. It then keeps passing after the thing it guards is deleted, and inverts into a tripwire against cleaning up the stale prose. Parse the structure, or assert the value the code actually resolves. Where only a text check is available, exclude comment lines:

  ```python
  # passes on `# v2 freed this workflow from a/b.json` — guards nothing
  assert "a/b.json" in text

  # fails when the DECLARATION goes, not when the comment does
  assert any(
      "a/b.json" in line
      for line in text.splitlines()
      if not line.lstrip().startswith("#")
  )
  ```

  Nothing fails when such a test goes vacuous — it passes more reliably than before — so no run will report it. The smell is the only signal: a grep-shaped assertion spanning a whole file, with no structure between the literal and the contract it claims to pin.
- **When a test freezes a file's content hash, hash newline-normalized text, not bytes.** Under `.gitattributes` `text` / `text=auto` handling the repo stores LF and a Windows checkout produces CRLF, so a byte hash encodes *the checkout*, not the content — it passes on the machine that recorded it and fails on the other OS. A cross-platform CI matrix turns that into a red on a file nobody touched.

  ```python
  # encodes the checkout's line endings
  sha256(path.read_bytes()).hexdigest()

  # encodes the content
  text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
  sha256(text.encode("utf-8")).hexdigest()
  ```

  Applies to any content-pinning test — golden files, fixture snapshots, sealed records, license or schema checks. For genuinely binary fixtures, hash the bytes and mark the path `binary` in `.gitattributes` so Git stops rewriting it.

- **When a table maps conditions to user-facing messages, parametrize over the TABLE.** A registry of retired keys, validation rules, or error strings is data, and a hand-picked set of cases tests the rows you thought of rather than the table. The failure mode is specific and quiet: a row can be **unreachable** — an earlier, broader check answers first and its message is the one a user sees — while every per-row test still passes, because they were written against reachable rows. Drive the parametrization from the mapping so a row with no path to it fails.

  ```python
  # tests the three rows you remembered, all of them reachable
  def test_a_retired_key_names_its_new_home():
      assert "climate.selected" in refuse({"clim_historical": "era5"})

  # fails when any row is shadowed, including rows added later
  @pytest.mark.parametrize("key", sorted(RETIRED_KEYS))
  def test_every_row_is_reachable(key):
      assert RETIRED_KEYS[key] in refuse(plant(key))
  ```

  Shadowing is what makes this worth a rule rather than a habit. A closed-key-set check, a schema-version gate, or any coarse guard that runs first will answer for a whole class of inputs, so the specific message is written, unit-tested in isolation, and never reached in a real run. Nothing goes red: the coarse check is correct, the fine message is correct, and only their ORDER is wrong. Fix it by ordering the specific check first, not by loosening the coarse one.

## Automated enforcement


When a project ships `ruff` or `mypy` configs, those are the tools to use whenever `testing-policy` selects a lint or type check; do not substitute another. The brain does not impose a fixed config — defer to the project's `pyproject.toml`. If a project lacks any linter config, suggest adding `ruff` (formatter + linter in one tool) before adding bespoke style enforcement.
