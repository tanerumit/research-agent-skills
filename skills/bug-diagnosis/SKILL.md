---
name: bug-diagnosis
description: >
  Use when a bug, error, exception, crash, failing test, or performance
  regression needs diagnosis. Trigger when the user says diagnose, debug this,
  fix this error, investigate this bug, troubleshoot this, find the problem, why
  is this failing, something is broken, throwing, failing, or slow, or pastes a
  stack trace or traceback. Covers Python, R, and shell defects. Not for
  quality-reviewing a diff or PR when nothing is broken, not for the check
  budget around a change (use `testing-policy`), and not for refactoring
  working code for testability (use `design-audit`).
theme: process
version: v0.2.0
---

# Bug Diagnosis

A discipline for hard bugs and performance regressions: build a tight,
red-capable feedback loop first, then let bisection, hypothesis-testing, and
instrumentation consume it. Skip a phase only with a named reason it does not
apply.

## Scope

Diagnose and fix a reported defect — an exception, wrong output, crash,
failing test, or slowdown — in Python, R, or shell code. Authority starts at a
symptom and ends at a verified fix plus a regression guard. The load-bearing
move is Phase 1: constructing a repro loop that goes red on *this* bug. When the
fix reveals a structural cause (no test seam, tangled callers), hand the
architecture finding to `design-audit`.

## Non-Goals

- Do not quality-review a diff or PR when nothing is broken; this skill starts at a symptom.
- Use `testing-policy` for the check budget around the fix. This skill owns the repro loop and the single regression guard that comes out of it, never how much verification the change as a whole needs.
- Route refactoring of working code for testability or module depth to `design-audit`.
- Route Python or R idiom review of a change to `python-discipline` or `r-discipline`.
- Route pipeline output-drift locking to `scientific-workflows` (numerical baselines).
- Write only the single regression test that guards the fixed bug; defer standing up a broad suite to a testing task.

## Operating Rules

- Build the feedback loop before committing to a fix, and never apply a fix on
  an unverified hypothesis — jumping straight to a fix on a hunch is the exact
  failure this skill prevents. When no runnable loop is possible (production-only,
  environment, or intermittent faults), reason from preserved evidence but label
  every cause explicitly provisional and hold the fix until it is verified.
- Tighten the loop as a product: make it faster (cache setup, narrow scope),
  sharper (assert the exact symptom, not "did not crash"), and more
  deterministic (pin time, seed RNG, isolate filesystem, freeze network).
- Raise the reproduction rate for a non-deterministic bug rather than chase a
  clean repro — loop the trigger, parallelise, add stress, narrow timing
  windows. A 50%-flake bug is debuggable; keep raising the rate until it is.
- Scale hypothesis breadth to ambiguity: generate 3–5 ranked, falsifiable
  hypotheses when more than one cause is plausible, each stating its prediction
  ("if X is the cause, changing Y makes the bug disappear"). A precise traceback
  with one obvious cause needs one hypothesis, not invented alternatives. A
  hypothesis with no prediction is a vibe — sharpen or drop it.
- Consult the user before expensive, risky, or domain-dependent probes rather
  than before every instrumentation step; their domain knowledge re-ranks
  hypotheses cheaply. Proceed on the current ranking if the user is away.
- Change one variable per probe, and map each probe to a specific prediction.
  Prefer a debugger or REPL breakpoint over logs; prefer targeted boundary logs
  over "log everything and grep".
- Tag every temporary debug log with a unique prefix such as `[DBG-a4f2]` so
  cleanup is a single grep.
- Measure first for a performance regression (baseline timing, profiler, query
  plan), and take repeated measurements for noisy timings — report the
  distribution rather than a single number. Bisect only when ordered known-good
  and known-bad states exist; a regression may instead come from data,
  dependencies, configuration, or environment, not a commit.
- Write the regression test before the fix when a correct seam exists — one that
  exercises the real bug pattern at its call site. Record the absence as a
  finding when no correct seam exists: the architecture is blocking lock-down.
  Hand it to `design-audit` after the fix lands, not before.
- Consult `references/error-patterns.md` to classify a raw error fast, but let
  the loop confirm the cause — a matching pattern is a hypothesis, not a verdict.

## Workflow

0. **Frame.** Capture the symptom, the exact expected-versus-actual behavior,
   the environment (versions, OS, shell), and recent changes; preserve the
   evidence (error text, stack trace, logs, triggering inputs) before it is
   lost. This orients the loop — it is not permission to theorise a fix.
1. **Feedback loop.** Construct a command that drives the bug's code path and
   asserts the user's exact symptom. Pick a construction from
   `references/feedback-loops.md` (failing test → HTTP script → CLI+fixture diff
   → captured-trace replay → throwaway harness → property/fuzz → bisection →
   differential → HITL). Done when one already-run command is red-capable,
   deterministic, fast, and agent-runnable. When a runnable loop is genuinely
   impossible, record why, reason from the Phase 0 evidence as explicitly
   provisional, and hold any fix until it is verified — do not proceed to a
   confident fix without a loop.
2. **Reproduce + minimise.** Run the loop, watch it go red on the *user's*
   failure mode (not a nearby one). Then shrink the repro one element at a time,
   re-running after each cut, until every remaining element is load-bearing.
3. **Hypothesise.** Scale breadth to ambiguity — one hypothesis for an obvious
   cause, 3–5 ranked falsifiable ones when the cause is unclear. Consult the
   user before expensive or risky probes; proceed on the current ranking if
   they are away.
4. **Instrument.** Probe one variable at a time against the predictions, using
   tagged logs or a debugger. For a performance regression, measure against a
   baseline with repeated runs and bisect only between known-good and known-bad
   states.
5. **Fix + regression test.** Turn the minimised repro into a failing test at a
   correct seam, watch it fail, apply the fix, watch it pass, then re-run the
   Phase 1 loop against the original un-minimised scenario. If no correct seam
   exists, document the absence.
6. **Cleanup + post-mortem.** Verify the original repro no longer reproduces;
   the regression test passes (or its absence is documented); all `[DBG-...]`
   logs and throwaway prototypes are removed; and the confirmed hypothesis is
   recorded in the final diagnosis report (and in the commit or PR message when
   one is created under `git-workflow`). Then ask what would have prevented the
   bug — if the answer is architectural, hand specifics to `design-audit`.

## Verification

- Confirm the Phase 1 command was actually run at least once and its output
  showed the user's symptom — a loop that was never run red is not a loop.
- Confirm the fixed code passes the loop and the minimised scenario no longer
  reproduces.
- Confirm no `[DBG-...]` markers or throwaway harnesses remain (grep the prefix).
- Hand off to `skill-maintenance` for score-only or benchmark review of this
  skill, and to `brain-agent-system` for manifest and activation wiring (this
  draft is not yet activated).

## Output

Deliver the fix plus a diagnosis trail: the Phase 1 command and its red-then-green
output, the minimised repro, the confirmed hypothesis (recorded in the report,
and in the commit or PR message when one is created under `git-workflow`), and the
regression test (or a documented note when no correct seam exists). Surface any
architectural cause as a `design-audit` handoff, not an inline refactor.

## References

- `references/feedback-loops.md` — full menu of repro-loop constructions,
  tightening tactics, non-deterministic strategy, and the HITL fallback. Load in
  Phase 1 when choosing how to build the loop.
- `references/error-patterns.md` — error-type→strategy table, Python/R/shell
  gotchas, and debugging commands (pdb, git bisect, profilers). Load when
  classifying a raw error or reaching for a tool.
