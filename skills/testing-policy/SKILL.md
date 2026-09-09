---
name: testing-policy
description: >
  Use before verifying any code change, to set the check budget — a bug fix,
  refactor, dependency bump, aggregation change, a figure, plot or notebook
  edit, or release prep. Trigger when asking how much testing is enough,
  whether to run the full suite, what to check before results are shared,
  whether a numerical difference is material, when a suite is too slow for
  the gate or a targeted subset is proposed, or when setting a repo's
  `.testing-policy.yml` pin. Not test craft (`python-discipline`,
  `r-discipline`), defect diagnosis (`bug-diagnosis`), or fingerprinting
  (`scientific-workflows`).
theme: process
version: v0.4.0
---

# Testing Policy

## Scope

Decides **how much** verification a change needs, **when to escalate**, and **when to stop**. Language-agnostic; applies to Python and R work alike. It governs the effort budget, not the technique — the discipline skills own how a good test is written.

## Non-Goals

- Use `python-discipline` / `r-discipline` for test craft and the per-language check ladder (each defines its own validation reference — `python-validation.md`, `r-validation.md`). This skill decides *whether* to run that ladder and *how far*; those skills define it.
- Use `bug-diagnosis` for the repro loop and diagnosis of a reported defect. This skill only sets the budget around that loop — one regression test, seen red — and defers the mechanics of building it.
- Use `scientific-workflows` for fixture design, smoke-test gates, expected-output contracts, numerical fingerprint manifests, drift detection, and justifying an accepted baseline change.
- Use `reproducible-computing` for environment locks, rerun portability, and archival packaging.
- Use `hydro-model-validation` to judge whether a model result is plausible, and `robustness-metrics` for metric-layer method choices; this skill only decides whether that judgment is required.
- Do not maximize test count, coverage percentage, or number of tools run. Coverage is diagnostic information, never the objective.

## The two axes

Two independent decisions, made once per task:

| Axis | Values | The question |
|---|---|---|
| **Scope** | `rapid` (default) · `release` | How wide is the blast radius? |
| **Numerical claims** | `unaffected` (default) · `affected` | Could the *numbers* change meaning? |

They are independent. A one-line edit to a low-flow metric is `rapid` + `affected`: it needs a reference case, not the full suite. Packaging a CLI is `release` + `unaffected`: it needs the full suite, no hydrology.

Choosing a value on one axis never by itself sets the other. The single coupling is materiality: a numerical difference that changes a conclusion is by definition entering a decision, and therefore escalates scope too (see the classification table in `references/scientific-checks.md`). State both values when reporting.

## Selecting the scope

**`rapid` is the default.** Use it for implementation, debugging, refactoring, exploration, notebooks, docs, plot styling, and CLI wording.

**Escalate to `release` when the work leaves this machine or enters a decision.** That is the test — not the ceremony around it. Concretely:

- results, figures, or numbers go to a collaborator, a manuscript, a report, or a stakeholder
- a package, environment, or installation surface **that others install or rerun with** changes
- a tag, deployment, or milestone is being cut
- a public interface changes and other code depends on it
- the repository's own contribution rules demand full checks
- targeted checks already revealed breakage wider than the change

A routine `pixi add` or pin bump during your own development is not a release event; shipping that environment as the one a collaborator reruns is.

**Escalate the numerical axis when the change can move a number that means something**: equations, numerical algorithms, indicators and metrics, statistical transformations, interpolation, aggregation or resampling, unit handling, optimization, calibration, uncertainty propagation, or any data transformation that alters scientific meaning.

The axis is about the *numbers*, not about code — so it also fires with no code change at all: bumping a compute-path dependency (`numpy`, `scipy`, `pandas`, `xarray`, a model engine), extending a station record, or swapping a forcing dataset all move results. Bumping dev tooling (`pytest`, `ruff`, `click`) does not.

It is also about the numbers rather than the directory, so a figure script is not exempt: recoloring a panel leaves the axis `unaffected`, while changing the aggregation, unit, or filter behind that panel sets it to `affected` exactly as the same edit would in a library module. Judge the edit by what it does to the plotted values.

## The repo mode pin

A repository pins its default posture with a committed `.testing-policy.yml` at its root, read when selecting the axes:

```yaml
scope: rapid        # rapid | release — default scope for every task in this repo
numerical: default  # default | affected — 'affected' keeps the numerical axis always on
```

Resolution order, highest wins:

1. An explicit task instruction ("run release verification", "skip checks").
2. The committed pin.
3. Skill defaults (`rapid` + `unaffected`, with per-task escalation).

A pin sets the **default, not a ceiling**: the escalation triggers above still fire against a `rapid` pin, and no pin ever waives the seen-red regression test for a bug fix or the discrimination proof for a numerical check. A `scope: release` pin is the pre-release freeze — every task runs release scope until the pin is flipped back. Absent file → skill defaults, so unpinned repos behave exactly as before. Schema, validation, and worked examples: `references/configuration.md`.

## Measure the blast radius before deciding

Do not estimate dependants — look. Before choosing a scope, run one search for callers of the changed symbol:

```bash
rg -n "changed_function|from mypkg.module import" --type py    # Python
rg -n "changed_function\(" R/ tests/ inst/                      # R
```

Escalate to `release` when any of these hold:

- the symbol is re-exported from `__init__.py`, listed in `NAMESPACE`, or documented as public
- more than about three modules call it
- a pipeline rule, workflow entrypoint, or notebook calls it

Otherwise stay `rapid` and say which search established that.

## The rapid budget

Per task, by default:

- **one** targeted check command
- **zero** new tests — that is the default, not the floor of a range. Up to three when the change introduces behavior an existing test cannot reach; each one past zero is a decision you can name.
- no full-suite run, no repository-wide lint or type check

**When the budget does allow a test, write it before the implementation and observe it fail.** A test that passes the first time it runs tells you nothing about what it guards — it may be testing the wrong thing, testing the implementation you just wrote rather than the behavior you wanted, or missing the case entirely. The budget decides *whether* a test exists; this decides its *order*. For a bug fix, `bug-diagnosis` owns constructing that red-capable loop.

When a discipline skill's verification ladder is also loaded — the normal case for any Python or R change — this budget governs how far down that ladder to go. At `rapid`, run its steps against the **touched files only**, and count that whole invocation as the one check command. At `release`, run the ladder repository-wide as those skills specify; when the packaging or installation surface changed, also validate build and install, and defer environment locks and rerun portability to `reproducible-computing`.

Where the default holds, and where it does not:

- **Zero tests** is correct for a pure refactor already under test, docs, comments, CLI wording, and any change whose behavior an existing test already reaches. Run the existing test; add nothing. This is the default case, so it needs no justification — the justification belongs on every test past zero.
- **A cosmetic figure change** — palette, labels, layout, panel size, theme — is checked by rendering the figure and looking at it. That is the whole check: a render and an inspection, seconds of work rather than a suite run. Add no test; an assertion on a hex code or a label string restates the diff.
- **A figure change that moves the plotted values** — the aggregation behind the panel, a unit conversion, a filter, a different input series — sets the numerical axis to `affected` and gets the checks in *Numerical claims: affected*, whichever directory the edit landed in. Decide by what the change does to the numbers, not by whether the touched files look like plotting code.
- **One test is mandatory for a bug fix**, and it must be observed failing against the unfixed code before the fix lands — a regression test never seen red proves nothing. `bug-diagnosis` owns how to build that red-capable loop; this budget only insists the loop exists and that exactly one guard comes out of it.
- **Two or three** when the fix has a boundary — an empty input, a NA path, a zero-division edge — that the single case does not reach.

Prefer one strong test over three shallow ones. Test changed behavior at its public surface, not internal structure.

Exceeding the budget is allowed, and requires naming the concrete reason in the report.

## Numerical claims: affected

Software verification asks *does the code do what I wrote*. Numerical verification asks *is the number right*. When the numerical axis is `affected`, add at least one check that could fail on a plausible wrong answer — an invariant, a reference case, or an independent derivation. Load `references/scientific-checks.md` to choose it.

Two rules that hold regardless of scope:

- **Prove the check discriminates.** Run it against the pre-change code, or perturb an input, and confirm it fails. A mass-balance assertion that passes on broken code is decoration.
- **Classify every numerical difference** before accepting it: floating-point noise, intended method change, software regression, or scientifically material shift. Say which. Never widen a tolerance to make a red check green.

`affected` does not imply `release`. Verify the changed calculation narrowly and stop.

## When the repository has no tests

Much scientific code has no suite at all. Do not scaffold one as a side effect of an unrelated change. Instead, in descending preference:

1. Run the affected script or function on real inputs and check the output against a stated expectation.
2. Add an inline `assert` (Python) or `stopifnot()` (R) at the boundary the change touches.
3. Print the invariant — a balance, a total, a range — and compare it before and after.

Report which of these stood in for a test. Propose a test file only when the user asks, or when the same manual check has now been repeated across tasks.

## Stopping rules

Stop when the changed behavior is demonstrated, the specific failure mode is protected by a check known to discriminate, the directly affected tests pass, and any applicable invariants hold. Then state the residual risk and stop.

Treat a conceivable-but-unprotected case as reportable residual risk rather than licence to keep going. Treat the full suite as a `release`-scope tool, reached for when the blast radius earns it. Treat scientific code as a reason to pick the numerical axis, not the scope axis.

## When the gate is too slow to reach for

The full suite is worth reaching for because it runs everything. When it becomes slow enough that someone proposes running less of it, reduce its **cost**, not its **coverage** — cost is nearly always fixable, while coverage lost to a selection heuristic is invisible exactly when it matters.

Two rules hold before any selection scheme is designed:

- **Profile first.** Suite runtime is a short tail, not a broad average, so a test *count* rarely explains it. Get the slowest tests (`pytest --durations=25`) before assuming which ones to drop.
- **Parallelism before deselection.** Independent tests on one core of many is the usual cause, and fixing it costs no coverage — unlike every selection scheme, which trades coverage for time.

Change-based selection is the last resort, not the first, because the tests it systematically misses are the ones that catch what a local check cannot: meta-tests that read source as *text* have no import edge to the file they protect, and are invisible to filename maps and coverage-derived tooling alike. Load `references/suite-cost.md` before designing one.

## Reporting

Scale the report to the scope.

**`rapid`** — one line:

```text
Verification: rapid / numerical unaffected — pytest tests/test_routing.py passed;
added no test (the refactor is covered by the existing case); full suite not run
(change is local to one function).
```

The zero-test line is the common shape, not an edge case. When the numerical axis is `affected`, the same line names the check that was added and shown to discriminate:

```text
Verification: rapid / numerical affected — pytest tests/test_indicators.py::test_q90 passed;
added one reference case, confirmed red against the pre-change code; full suite not run.
```

**`release`** — the structured block:

```text
Verification
- Scope: release · Numerical claims: affected
- Why: results go to the basin report
- Added: 1 regression test, 1 water-balance assertion
- Ran: pytest -q; ruff check .; mypy src/
- Result: 214 passed, 3 skipped (skipped need private forcing data)
- Not run: full multi-basin workflow — 6h runtime, unchanged code path
- Residual risk: multi-reservoir routing untested against the new aggregation
```

Report deliberately skipped checks and residual risk in both cases. Silence about an omitted check reads as a check that passed.

## Verification

- Confirm both axes were stated, with the reason for each escalation above default.
- Confirm `.testing-policy.yml` was checked, and any pin honored or overridden with a stated reason.
- Confirm the blast-radius search was actually run, and name it.
- Confirm a bug fix has a test that was observed failing first, and that any other test added under the budget was likewise written before its implementation and seen to fail.
- Confirm any numerical check was shown to discriminate.
- Confirm the report names skipped checks and residual risk.

## References

- `references/scientific-checks.md` — load when the numerical axis is `affected`: invariant catalogue, reference cases, tolerance selection, discrimination tests, materiality.
- `references/policy-selection.md` — load when the scope decision is genuinely ambiguous, or when benchmarking this skill: worked examples for all four combinations plus decision fixtures.
- `references/configuration.md` — load when reading, writing, or validating a repo's `.testing-policy.yml` pin: schema, resolution order, and worked pin examples.
- `references/suite-cost.md` — load when a suite is too slow to run at the gate, or when a change-based selection scheme is being proposed: how to profile it, the fix order (parallelise, cut per-test cost, tier with markers that deselect), and the two classes of test that selection systematically misses.
