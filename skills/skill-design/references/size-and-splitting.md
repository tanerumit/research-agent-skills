# Size and splitting

Load this when `SKILL.md` or any reference is over its budget and must be cut.
`SKILL.md` carries the budgets and the invariants; this file carries the
argument, the technique, and the calibration.

## Why the reference is the unit of loading

Moving bulk out of `SKILL.md` only pays off if the destination can be loaded
separately from everything else. A router line pointing at a 6,000-word file
charges every question that line answers the full file, including the sections
the agent never asked about — so a "lean `SKILL.md`" can sit on top of
references that cost more per query than the body it replaced.

Split by the questions the router asks, not by chapter: give each router line
its own destination (`layout-help.md`, `layout-runtime.md`,
`layout-patterns.md`), and prefer several small references over one that covers
a whole domain.

Calibration: across this portfolio the median reference is ~570 words and the
95th percentile ~1,760, so 2,000 is already generous and 4,000 is a clear
outlier.

## Split a workflow skill by phase gate

When a phase-structured skill's body has outgrown its budget but "everything is
needed at invocation time," keep every decision gate and safety invariant in
`SKILL.md` and move each phase's *execution procedure* to a reference bound by
a mandatory load line at that phase's gate (*"Before executing X, read
`<phase>.md`"*).

Restate a safety-critical invariant inline as a one-line invariant rather than
leaving it behind a load that might be skipped; let the reference carry the
forensics.

Calibration: this cut `git-workflow` 44% (v0.32.0) after three flat-trim passes
had stalled, without demoting any incident-born rule.

## Keep example paths unresolvable-proof

The reference check resolves every path-shaped token under `references/`
against the skill's own directory, so an illustrative placeholder, or a glob
standing for another skill's files, reads as a dangling reference — and a
dangling reference is a hard score cap, not a deduction.

Motivation: on 2026-08-12 `skill-design` and `testing-policy` were both pinned
at 80/100 by exactly this — one template placeholder, one glob describing
sibling skills' validation files — and the first draft of the rule re-tripped
the check by quoting the pattern it warns about. Neither skill had a real
missing file.
