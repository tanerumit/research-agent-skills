# Feedback Loops

The feedback loop is the whole skill. With a tight signal that goes red on
*this* bug, everything downstream — bisection, hypothesis-testing,
instrumentation — just consumes it. Without one, no amount of staring at code
finds the cause. Spend disproportionate effort here; be aggressive and creative.

## Ways to construct a loop — try roughly in this order

1. **Failing test** at whatever seam reaches the bug — unit, integration, e2e.
2. **HTTP / curl script** against a running dev server.
3. **CLI invocation** with a fixture input, diffing stdout against a known-good snapshot.
4. **Headless UI script** (Playwright / Puppeteer) that drives the interface and asserts on DOM, console, or network.
5. **Replay a captured trace.** Save a real request, payload, or event log to disk and replay it through the code path in isolation.
6. **Throwaway harness.** Spin up a minimal subset of the system — one function, one service, mocked deps — that exercises the bug path with a single call.
7. **Property / fuzz loop.** For "sometimes wrong output", run many random inputs and watch for the failure mode.
8. **Bisection harness.** If the bug appeared between two known states (commit, dataset, version), automate "boot at state X, check, repeat" so `git bisect run` can drive it.
9. **Differential loop.** Run the same input through old-vs-new version (or two configs) and diff outputs.
10. **HITL loop.** Last resort when a human must act. Structure it: give the human one explicit action and one thing to report, feed their captured output back into the loop, and keep iterating. An unstructured "try it and tell me" is not a loop.

Build the right loop and the bug is 90% fixed.

## Tighten the loop

Once you have *a* loop, treat it as a product and improve it:

- **Faster** — cache setup, skip unrelated init, narrow the test scope.
- **Sharper** — assert the specific symptom (exact exception, exact wrong value), not "did not crash".
- **More deterministic** — pin the clock, seed the RNG, isolate the filesystem, freeze the network.

A 30-second flaky loop is barely better than none; a 2-second deterministic one
is a debugging superpower.

## Non-deterministic bugs

The goal is a higher reproduction rate, not a clean repro. Loop the trigger
many times, parallelise, add stress, narrow timing windows, inject sleeps at
suspected race points. A 50%-flake bug is debuggable; a 1%-flake bug is not —
keep raising the rate until it is, then debug against the raised rate.

## Completion criterion

Phase 1 is done when you can name **one command** — a script path, a test
invocation, a curl — that you have **already run at least once** (paste the
invocation and its output) and that is:

- **Red-capable** — drives the actual bug code path and asserts the user's exact
  symptom, so it goes red on this bug and green once fixed. Not "runs without
  erroring".
- **Deterministic** — same verdict every run (for flaky bugs, a pinned high
  reproduction rate).
- **Fast** — the fastest representative signal available; seconds where
  possible. When the full pipeline legitimately runs in minutes, build a
  two-tier loop: a fast representative diagnostic to iterate against, plus the
  original end-to-end run for final verification. Relative speed is what
  matters — trim everything not load-bearing for the failure.
- **Agent-runnable** — runnable unattended; a human enters only through a
  structured HITL loop.

## When you genuinely cannot build a loop

Stop and say so explicitly. List what you tried. Ask the user for one of:
(a) access to an environment that reproduces it, (b) a captured artifact (HAR
file, log dump, core dump, timestamped screen recording), or (c) permission to
add temporary production instrumentation. Do not proceed to hypothesise without
a loop.
