# Run artifacts and schemas

File layout, ownership, and schemas for a design-review-loop run. Load at run
start and on resume. Stage semantics: `stage-contracts.md`.

## Run directory

`<target-repo>/<working-docs>/design-runs/<slug>/`; slug = 2–5 kebab-case words
naming the change.

**A documented repo grammar wins.** If the target repo documents its own folder
layout (e.g. a `dev/README.md` table naming which folder holds what), put the run
dir under the folder it names for ephemeral working material — do not create a
sibling. Only where the repo documents no convention does a generic default
apply (`dev/working/design-runs/<slug>/`, or `dev/drafts/…` in a repo using that
name).

| Artifact | Writer (single) | Notes |
|---|---|---|
| `status.md` | Driver | Run-state manifest (schema below); the resume source |
| `intake.md` | Driver | Change request verbatim; problem, constraints, decision criteria, success criteria, non-goals |
| `review-brief.md` | Driver | Instantiated from `external-review-brief.md` at the first external round (nothing consumes it earlier; matches SKILL.md § References). Its **review contract** (role, lenses, evidence burden, output contract) is immutable thereafter; its **settled-framing block is run state, refreshed at every dispatch** from the gate records in `status.md`. Freezing the framing half makes the brief false as soon as a gate rules mid-loop |
| `design-vN.md` | Author | One file per version, never overwritten; append-only series |
| `internal-review-<lens>.md` | The lens reviewer (or its capture process) | Immutable verbatim output, verdict schema |
| `internal-review-index.md` | Driver | Aggregation index: may group duplicate findings; preserves every original ID, severity, and text by reference; never deletes or re-grades. **Requires a conflicts section** (below) |
| `external-review-r<n>.md` | Capture process (`codex exec -o`) | Immutable verbatim output |
| `ledger.md` | Author (appends); driver adds severity-change entries, and arbitration entries whenever no author spawn is running | Append-only |
| `observations.md` | Driver (appends) | Process-friction log for skill improvement (SKILL.md operating rule); process notes only, never design content; feeds the post-run retrospective |

One writer per artifact, per `workflow-driver`'s invariant.

## Index conflicts section (required)

Grouping duplicates is the index's obvious job; recording **disagreements** is
its valuable one. Two independent lenses reaching opposite conclusions marks the
place a design is under-determined, so the index carries a conflicts section
holding both readings intact, neither resolved by the driver:

- **Factual contradictions** — one lens raises a finding another lens checked and
  deliberately declined to raise. Record both, with the evidence each cited and,
  where one exists, the cheap empirical test that would settle it.
- **Severity divergences** — the same defect graded differently by two lenses.
  Each original ID is dispositioned at *its own* filed severity; the "never
  re-grade" rule already forbids harmonizing them, and the conflicts section is
  where that is made visible rather than silently preserved.

The author adjudicates these with evidence, or the user does at a gate. A driver
that flattens a contradiction into one reading has destroyed the panel's most
informative output.

## Verdict schema

Every review — internal lens or external round — must reduce to:

```yaml
verdict: approve | revise | reject
doc_version: <design-vN.md reviewed>
findings:
  - id: <lens-or-round>-<seq>        # e.g. risk-3, ext2-1
    severity: blocking | major | minor
    section: <design-doc heading>
    finding: <one-paragraph claim>
    rationale: <why it matters>
    suggested_fix: <optional>
```

IDs are stable and never reused. Consistency rule and severity definitions:
`findings-and-closure.md`.

**Reviewer placeholders are schema-invalid on purpose.** A reviewer spawn told to
put its file on disk first writes `verdict: IN_PROGRESS` with an empty findings
list, and swaps in a real verdict only when its findings are complete. A
placeholder that used a *valid* verdict would be indistinguishable on disk from a
genuine "revise, no findings" review, so a driver reconciling on `status.md`
alone would mark the stage done and carry empty verdicts into the ledger. Treat
any verdict outside `approve | revise | reject` as an unfinished review and
re-run that reviewer.

## Ledger schema

Append-only, one row per **original finding ID**:

```
| ID | Round | Severity | Disposition (accepted / rejected / deferred / withdrawn) | Resolution or rationale | Doc version |
```

Disposition rules and escalation: `findings-and-closure.md` § Ledger rules.

## `status.md` run-state manifest

```yaml
---
run: <slug>
target-repo: <bare repo name>
genre: workflow-spec | method-spec | decision-record   # per design-document;
  # a milestone/refactor design (goal, what-changes, commit plan,
  # alternatives) maps to decision-record — the nearest genre; note the
  # mapping in intake.md rather than inventing a new enum value
author-binding: <role or "generic">
started: YYYY-MM-DD
variant: lean | full         # lean (default) = domain + risk lens, 1 external
                             # round; full = promoted (architecture + repo-fit
                             # lenses, cap 2)
stage: <id of the stage currently open>
external-rounds-completed: <n>
dispatches:                  # per-tier spawn count = the quota meter
  opus: <n>
  fable: <n>                 # Fable spend; each full-context spawn is one unit
gates:
  G1: pending | approved YYYY-MM-DD | returned YYYY-MM-DD <why>
  G2: pending | approved YYYY-MM-DD | returned YYYY-MM-DD <why>
flags: []          # e.g. single-vendor-fallback, rejected-major-pending-G2,
                   # promoted-lean-to-full, fable-escalation-<round>,
                   # round-2-waived
round-2:           # present once the stage-6 revision is done
  dispatched: yes | waived
  triggers-checked: [mechanism-changed, rejected-blocking-major]
  fired: []        # empty on a waiver — this list IS the justification
---
```

`fable` increments for the stage-1b domain lens and for a revision spawn
escalated on a re-raise (`roles-and-recovery.md` § Role bindings); every other
spawn increments `opus`. Precise token counts are not tracked — the runtime does not reliably
surface per-subagent tokens; the dispatch count is the honest quota unit.

The dispatch count is the run's only cost instrument. Any post-run review of
this loop labels every cost and benefit it states **measured / estimated /
assumed** — an unlabelled estimate reads as a measurement.

Body: a stage log, one line per completed stage in execution order:

```
- [done] 0-intake — outputs: intake.md
- [done] 1-draft — outputs: design-v1.md
- [done] G1 — approved 2026-07-19 (provisional alternative: <name>)
- [done] 2-internal-panel — outputs: internal-review-risk.md,
  internal-review-architecture.md, internal-review-repo-fit.md,
  internal-review-index.md
- [done] 3-revision-r1 — outputs: design-v2.md, ledger rows risk-1..repo-2
- [done] 4-external-r1 — outputs: external-review-r1.md (doc_version: design-v2.md)
- [open] 5-convergence-r1

A waived round 2 gets its own stage line naming the outcome, so a later reader sees
the decision rather than an absence (`- [done] 6-revision-r2 — round 2 WAIVED, no
trigger fired; scoped verification pass on D13-D14 → G2`). A waiver with a
non-empty `fired` list is a contradiction the pre-gate structural checks reject.
```

Every external-review line records the `doc_version` its verdict covers, and
arbitration events get their own lines (`- [done] arbitration — ext1-4:
user ruled accepted, ledger updated`). A round-cap arbitration that mandates
fixes is followed by a stage-6a line
(`- [done] 6a-arbitration-revision — outputs: design-v5.md, ledger rows
ext3-1..2 (per arbitration rulings)`).

## Ordering and resume rules

- **Write-then-mark:** an artifact is written to disk before its stage line is
  marked `[done]`. A crash between the two leaves a written artifact and an
  open stage — safe, because of the reconcile rule below.
- **Edit `status.md` with a mechanism that FAILS LOUDLY on a missed anchor.**
  Write-then-mark guards a crash between artifact and mark; it does not guard a
  *mark that silently no-ops*. A scripted `str.replace()` (or any
  search-and-replace returning the input unchanged when the pattern misses)
  writes nothing, exits 0, and commits clean while the stage log loses entries.
  Use an editor that errors on a non-matching anchor, or a script that exits
  non-zero when any anchor is absent. This inverts the reconcile rule's failure
  mode into its worst case: the *artifacts* are on disk and the *log* is missing,
  so a resume re-runs a recorded-as-absent stage — and if that stage is a capped
  external round, the cap is spent regenerating a file that already exists.
- **Reconcile on resume:** a resuming driver lists the run dir, compares
  artifacts on disk against the stage log, and re-runs any stage whose outputs
  are missing **or** unrecorded. Recorded-but-missing = corruption; stop and
  report rather than regenerate silently.
- **Idempotent retry:** re-running a stage overwrites nothing — a retried
  review round writes the next `r<n>` file only if the prior one is absent
  from disk; a retried revision continues the `design-vN` series. Ledger rows
  are keyed by finding ID: a retry updates no existing row and adds only rows
  for IDs that have none.
- Resume comes from `status.md`, never from conversational memory
  (`workflow-driver` invariant).

## Retention

Default: prune the run dir when the design lands — the ledger's essence
graduates into the design doc's revision log, and git history preserves the
rest. Keep the run dir only when the target repo's conventions call for an
audit trail.

What makes pruning safe is what stage 7 lands **verbatim** beside the design:
`intake.md`, the final `ledger.md`, and the final `external-review-r<n>.md` —
or, where the durable location admits only records of a fixed shape, the
commits that hold them, cited from the design's revision log. Those files are
already immutable and complete, so **emit no synthesized review record** on top
of them.

The ledger is also where **rationale belongs**: accrue superseded alternatives
and round-by-round argument there rather than in the design, whose body carries
the normative contract (`design-document` § Operating Rules).
