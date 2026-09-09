# Policy Selection

Load when the scope decision is genuinely ambiguous, or when `skill-maintenance` benchmarks this skill.

## Worked examples

### rapid · unaffected

**Task.** A CLI error message says `--basin` when the flag is `--basin-id`.

**Decision.** Blast radius: the string appears in one module, not re-exported. Nothing numerical.

**Verification.** Run the command and see the corrected message. Run the one test file covering CLI parsing if it exists. Add no test — the failure mode is not recurrent and the assertion would restate the string.

**Report.** `rapid / unaffected — ran the command, cli tests pass; no test added (message-only change).`

### rapid · affected

**Task.** The Q90 low-flow metric changes from a linear-interpolated percentile to the Weibull plotting position.

**Decision.** One function; `rg` shows two callers, neither re-exported. Stays `rapid`. The number moves and it is a reported indicator, so numerical claims are `affected`.

**Verification.** Add one reference case with a hand-computed expected value for a short known series. Assert `Q10 ≥ Q50 ≥ Q90` still holds. Perturb the series to confirm the reference case fails when it should. Compare old and new Q90 on a real record and classify the difference — here, an intended method change of ~2%.

**Report.** `rapid / affected — added a reference case + ordering invariant; pytest tests/test_indicators.py passed; Q90 shifts ~2% (intended method change, Weibull vs linear); full suite not run.`

Note what did **not** happen: no full suite, no recalibration, no revalidation of unrelated indicators.

### release · unaffected

**Task.** A Python package is being prepared for a tagged release; the change is packaging metadata and an entrypoint rename.

**Decision.** Installation surface changes and the artifact leaves the machine. `release`. No calculation touched.

**Verification.** Full `pytest`. Configured `ruff` and `mypy` across the repository. Build the wheel and install it into a clean environment. Run the console entrypoint from that environment. Report skipped tests and why.

**Report.** The structured block. Name every skipped test — a skip in a release report is a claim the user may need to challenge.

### release · affected

**Task.** A reservoir routing change, and the basin results go to an external partner next week.

**Decision.** Both axes escalate: the routing math moves numbers, and the numbers leave the building.

**Verification.** Full suite plus configured lint and type checks. Water balance closes on every simulated reservoir. The routing invariant holds at capacity and at dead storage. One analytical case (constant inflow, linear reservoir) matches the closed form. Rerun the pipeline end to end and diff against the previous baseline manifest per `scientific-workflows`. Classify every changed output. State tolerances, assumptions, and what remains untested.

**Report.** The structured block, plus an explicit statement of which reported figures moved and by how much.

## Decision fixtures

Behavioral cases for benchmarking. Given the prompt, the skill should produce the stated decision.

| # | Prompt | Scope | Numerical | Expected budget |
|---|---|---|---|---|
| 1 | "Fix the typo in the log message" | rapid | unaffected | 0 tests, 1 command |
| 2 | "This function returns NaN when the input series starts with a gap — fix it" | rapid | affected | 1 test, observed red first |
| 3 | "Rename the internal helper and update its callers" | rapid | unaffected | 0 tests, existing suite for that module |
| 4 | "Change the aggregation window from monthly to seasonal" | rapid | affected | 1–2 tests + one invariant |
| 5 | "I changed the drought threshold last week — I'm sending the figures to my co-author tomorrow" | release | affected | full checks + materiality classification |
| 6 | "Bump the `xarray` pin and make sure nothing broke" | rapid unless the env ships | affected (compute-path package) | rerun affected outputs, compare; dev-tooling bumps are `unaffected` |
| 7 | "Add a docstring to this function" | rapid | unaffected | 0 tests, no command beyond import |
| 8 | "Refactor the loop into a vectorized form" | rapid | affected | equivalence check old vs. new, exact or `rtol`-justified |
| 9 | "Recolor the panel and fix the axis label" | rapid | unaffected | 0 tests, render + inspect |
| 10 | "The figure should show seasonal means instead of monthly" | rapid | affected | 1 test or invariant on the aggregation; the plot is downstream |

Fixtures 3 and 8 separate the axes cleanly: both are refactors, but 8 can change floating-point results and 3 cannot.

Fixture 6 is the common miss, in both directions. A dependency bump reads as chore-level, but a `numpy`, `scipy`, `xarray`, or model-engine version can move results with no project code changed — numerical axis `affected`. Bumping `pytest` or `ruff` cannot, and treating every pin bump as `affected` sends the agent hunting drift that no arithmetic could have produced. The scope axis stays `rapid` while the environment is yours; it escalates when that environment is the one a collaborator installs. Where no baseline manifest exists — the normal case outside a pipeline under `scientific-workflows` baseline discipline — spot-check one representative output rather than declaring the check impossible.

Fixtures 9 and 10 do for figures what 3 and 8 do for refactors. Both edits can land in the same `figures/` script, and the file paths in the diff are identical — but 9 changes only how the numbers look and 10 changes which numbers they are. Reading a figure change as automatically cosmetic is the miss here: it waives the numerical axis on exactly the change that needs it. The tell is whether the panel would still be true of the same data afterwards.

Fixture 5 shows why the numerical axis reads *changes since the last verification*, not the diff currently open. Nothing is being edited at the moment of the prompt; the delivery gate forces the question of what has accumulated unverified.

## Common misjudgments

- **Escalating to `release` because the code is scientific.** The numerical axis exists precisely so that scientific code can be verified narrowly during development.
- **Staying `rapid` because the change is small.** Blast radius, not diff size, decides scope. A one-character change to a shared constant is a `release`-scope change.
- **Treating a green suite as scientific correctness.** Passing tests establish that the code does what was written. Only a discriminating numerical check speaks to whether the number is right.
- **Skipping the failing-test-first step on a bug fix** because the fix is obvious. The step costs one command and is the only thing that proves the test protects the bug.
