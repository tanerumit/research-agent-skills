# Python Validation

## Minimum Checks

- Compile every touched Python module with `py_compile`.
- Run matching pytest files when they exist.
- Run configured type checks such as `mypy` or `pyright` when present.
- Run configured lint checks such as `ruff` when present.

## Report Surface

- State commands run and results.
- Flag skipped checks and residual risk.
- Call out public API changes, changed warnings/errors, and numerical behavior changes.

## Testing guidance


Everything below applies **once `testing-policy` has authorized a test at all** — it owns whether one is warranted and how many. This section only says what a test should assert and how it should be written once one is on the budget.

- Use **`pytest`** as the standard. `unittest.TestCase` only when the project already commits to it.
- Test **behavior**, not implementation trivia. Prefer public contracts over private helpers.
- Use **`@pytest.mark.parametrize`** for input/output tables. Don't write five near-identical test functions.
- Use **fixtures** for shared setup. Keep fixtures local to the test file unless multiple test files need them, then move to `conftest.py`.
- **Deterministic by default.** Explicit seeds for stochastic code; no timing-sensitive assertions; no environment-dependent paths.
- **A test that spawns a tool subprocess neutralizes the ambient variables that tool reads.** `git` honors `GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE`, and friends; a Git hook exports them, so a suite run from `pre-commit` redirects every `git` call a test makes in its own `tmp_path` repository at the real repository and fails in ways no standalone run reproduces. Scrub them once in `conftest.py` (`os.environ.pop`), not per call; the same applies to `PYTHON*`, proxy, and locale variables for other tools. A test that passes standalone but fails inside a hook gate is this defect until proven otherwise.
- Cover, **within the budget**: input validation; `None` / empty / boundary cases; return structure (type, length, keys); explicit error paths via `pytest.raises`. This is a menu of what a test can assert, not a quota to fill — one strong test beats four shallow ones.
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


When a project ships `ruff` or `mypy` configs, run them as part of validation. The brain does not impose a fixed config — defer to the project's `pyproject.toml`. If a project lacks any linter config, suggest adding `ruff` (formatter + linter in one tool) before adding bespoke style enforcement.
