# Suite cost — make the gate cheap, not narrow

Load when a suite is slow enough that someone proposes running less of it: "can we only test the files we changed", "the full suite takes too long to run before merging".

The full suite earns its place as the release gate precisely because it runs everything. When it becomes too slow to reach for, reduce its **cost**, not its **coverage**. Cost is nearly always fixable. Coverage lost to a selection heuristic is invisible exactly when it matters — the run is green, and the test that would have failed was never chosen.

This is a policy question, not test craft: the discipline skills own how one test is written, this decides whether the gate is affordable enough to keep reaching for.

## Measure first — the test count is rarely the cause

Suite runtime is almost always a short tail, not a broad average. Profile before designing anything:

```bash
pytest --durations=25 -q          # the slowest 25 tests, with times
pytest --collect-only -q | tail -1 # how many tests there actually are
```

```r
testthat::test_local(reporter = testthat::ProgressReporter$new())  # per-file timings
```

A measured instance, one ~1,900-test Python suite at 873 s: the 0.46 s/test average invites "too many tests", and the distribution says otherwise. One 12-test file took 107 s (each test shelled out to a workflow planner), four figure tests in another file took 29 s between them, and 15 tests already carrying a `slow` label accounted for ~300 s. Deselecting whole files would have dropped hundreds of millisecond tests and left the tail untouched.

## Fix cost in this order

1. **Parallelise.** Most suites are independent tests on one core of many. `pytest-xdist -n auto`, `testthat` parallel workers. Coverage is unchanged, which is what makes this the first move rather than the last.

   **Find the shared-state tests before enabling it.** Anything that writes to a fixture directory, launches a real subprocess against a shared tree, takes a lock, or touches a database will corrupt a sibling running concurrently. Grep for `subprocess`, `system2()`, and shared fixture paths, then pin those to one worker (`--dist loadfile`, an `xdist_group` marker) rather than hoping.

2. **Cut per-test cost where the cost is not the assertion.** Common and usually free:
   - a figure rendered at **publication resolution** inside a test whose assertion is about structure — the dpi only affects the shipped artifact, so override it in a fixture. Expect a modest win and verify it: in one measured case four figure tests fell 29 s to 20 s, while sibling tests that *build* a figure without saving it did not move at all, because layout and draw dominated rasterisation.

   **Re-measure in the same grouping.** A single-file run is dominated by import warm-up, so "this file went from 85 s to 44 s" compares two different things and overstates the win. Compare per-test durations, in the same file set, and normalise against a test the change cannot have affected — if those moved too, the machine drifted, not the code.
   - a fixture rebuilt per test that could be session-scoped;
   - a real subprocess launched where an in-process call answers the same question.

3. **Tier with markers that actually deselect.** A fast tier that skips the contract/integration/slow classes, and a documented full tier. A marker that labels but deselects nothing is dead weight — wire it into a tier or delete it.

4. **Only then consider selection**, and see below for why it is last.

## Why "only test what changed" is the wrong lever

Two classes of test are systematically missed by change-based selection, and both are the kind that catch real defects:

- **Meta-tests that read source as text.** A test that scans files for a forbidden pattern — a banned import, a naming rule, a declared-output list, a licence header — has no import edge to the file it protects. Neither a filename map nor coverage-derived selection will connect them: coverage records which lines a test *executed*, and reading a file as text executes none of them.
- **Tests whose name does not match the module they guard.** A helper guarded by a test named for its consumer, or a config list guarded by a suite named for the scheme it feeds rather than the file it reads.

Both were observed in a single session's change: each caught a genuine defect — one of them would have crashed a pipeline rule at runtime, invisible to imports and to a dry run — and a changed-files heuristic would have selected neither.

If selection is still wanted once cost is fixed, prefer coverage-derived tooling (`pytest-testmon`) over a hand-maintained map — a hand-maintained map rots silently, and is wrong precisely when it matters — and keep the full suite as the merge gate regardless.

## The budget angle

Running the full suite repeatedly within one task is a symptom of a **growing change**, not of a slow suite. The ladder pays for it once, at the gate. Having paid it three times, the signal is that the change outgrew its plan: batch the remaining work and run once, rather than making the suite cheaper to run four times.
