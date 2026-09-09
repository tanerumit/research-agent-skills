# Stage contracts

How each stage of the design review loop is executed: who acts, on which inputs,
producing which outputs, under which stop conditions.

Grading and closure: `findings-and-closure.md`. Roles and recovery:
`roles-and-recovery.md`. Layout and schemas: `run-artifacts.md`.

## Author input set

Every author spawn — draft, every revision, finalize — receives exactly:

- `intake.md`
- the latest `design-vN.md`
- the cumulative `ledger.md`
- the review artifacts of the round being answered (if any)
- the gate record from `status.md`
- read access to the target repo

Nothing else — no conversational memory, no driver commentary; the handoff is
self-contained per `workflow-driver`'s dispatch discipline (scope, targets,
authority boundary, deliverable, no nested delegation).

**Spawn discipline — skeleton-first.** Every author brief instructs the spawn
to put its deliverable file on disk as its FIRST action — copy the prior
`design-vN.md` forward for a revision, or write the section skeleton for a
fresh draft — and edit it in place thereafter. A transport failure then leaves
a resumable partial rather than nothing.

**Brief discipline — point at findings, do not restate them.** A brief may
orient the spawn, but every finding's ID, severity, section, claim, and
suggested fix belong to its review artifact, which the brief names as
authoritative. Do not
paraphrase a finding from `internal-review-index.md`: the index groups by
*concern*, so a claim that appears under one group routinely originates in a
different lens's finding, and a paraphrase silently reattributes it. Where a
brief must quote, cite `<file>:<line>`.

**Reviewer spawns take the schema-invalid placeholder** (`verdict: IN_PROGRESS`)
rather than the author form of skeleton-first — rule and rationale in
`run-artifacts.md` § Verdict schema.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Stop / escalation |
|---|---|---|---|---|---|
| 0 | Intake — always runs; driver normalizes the change request into `intake.md`; the interactive `design-scoping` dialogue fires only for new-direction or underspecified work | Driver (human in dialogue when scoping fires) | Change request | `intake.md` (request verbatim; problem, constraints, decision criteria, success criteria, non-goals, **derived-artifact register**, **evidence register**, **domain-content flag**, **gate-materialization check** — per `evidence-and-gates.md`), run dir, `status.md` (`run-artifacts.md`) | User declines scope → abort run |
| 1 | Draft v1 — **or seed** (§ Seeding from an existing doc) | Author role (per-project binding, see `roles-and-recovery.md` § Role bindings), `design-document` procedure | Author input set (no reviews yet) | `design-v1.md` — self-contained, alternatives included | Author cannot ground the design in the repo → back to stage 0 |
| 1b | Domain review (pre-G1) — runs only when `intake.md` records **domain content** (`evidence-and-gates.md` § Domain-content flag); otherwise a logged waiver | Domain lens (`roles-and-recovery.md` § Role bindings), loading `claim-evaluation` | `design-v1.md` + `intake.md` (problem, decision criteria, **evidence register**) + the brief's severity/verdict contract, with framing marked **provisional**, so the method itself is in scope | `internal-review-domain.md` (immutable, verdict schema) with a **premise-disposition** block: one line per evidence-register row — `supported` / `contested` (→ a finding) / `untestable as stated` (→ a finding naming the observation that would settle it) | Unstructured output → one re-dispatch with the schema, then the driver structures it, original preserved verbatim. Findings at framing level (method, question, decision criteria) are **presented at G1**, not deferred to stage 2 |
| G1 | **Human gate: framing** | User | `design-v1.md` + `internal-review-domain.md` where stage 1b ran | Approval of problem, constraints, decision criteria, and a **provisional** alternative, ruling on each framing-level domain finding (accept → carried to the stage-3 revision; reject → logged with reason; a rejected `blocking` still halts for arbitration) | Redirect → redraft (stage 1); reject → abort. A later **material framing change** (problem, scope, constraints, or selected alternative) at any stage returns here before review continues |
| 2 | Internal lens panel (parallel; runs once, before the first external round) | Lens reviewers (§ Role bindings) | `design-v1.md` + the brief's severity/verdict contract + **the G1 gate record from `status.md`, supplied as settled framing** — no chat context, no ledger | Per-lens `internal-review-<lens>.md` (immutable, verdict schema) → driver writes `internal-review-index.md` (incl. its required conflicts section), **folding in `internal-review-domain.md` as a fourth lens** — its findings are indexed, ledgered, and conflict-checked exactly like the panel's | Unstructured lens output → one re-dispatch with the schema, then the driver structures it in the index, original preserved verbatim. **Findings admitting scope-divergent resolutions → gate return (§ Gate return from the panel)** |
| 3 | Revision r1 | Author role (fresh spawn) | Author input set + internal review artifacts | `design-v2.md` + ledger rows for **every original finding ID** | Per-finding escalation (`findings-and-closure.md` § Ledger rules) |
| 4 | External review, round *n* (n = 1; n = 2 only after promotion) | External reviewer — headless `codex exec` per `workflow-driver` codex adapter, dispatched long-running/background so a slow stream does not hit the default tool timeout | The run's immutable brief + latest `design-vN.md`; with domain content the brief's **domain-referee lens set** (validity, feasibility, gaps); round 1 **clean-room** (doc only), round 2 adds `ledger.md` + `internal-review-index.md`. Verdict must name `doc_version` | `external-review-r<n>.md` (verbatim, immutable, verdict schema) | `codex exec` unavailable → `roles-and-recovery.md` § Failure modes. Verdict inconsistent with findings → one re-dispatch, then treat as `revise` |
| 5 | Convergence check — mechanical, **immediately after the review, before any edit** | Driver | `external-review-r<n>.md` + `ledger.md` | Converged → the reviewed `design-vN.md` proceeds **unchanged** to G2. Not converged → stage 6. Outcome recorded in `status.md` | **Cap:** 1 external round by default, 2 once promoted → human arbitration (user rules on each surviving finding; rulings logged) → stage 6a when any ruling mandates a fix, else G2 |
| 6 | Revision r*n*+1 | Author role (fresh spawn) | Author input set + round-*n* review | `design-v(N+1).md` + ledger rows, then the **round-2 trigger check** (`findings-and-closure.md` § Round 2) → triggered: stage 4; waived: logged waiver + scoped pass on the delta → G2 | Per-finding escalation (§ Ledger rules) |
| 6a | Arbitration revision — fires only when a round-cap arbitration ruling is "accepted, fix required" | Author role (fresh spawn) | Author input set + the arbitration record in `status.md` (per-finding rulings) | `design-v(N+1).md` with changes **confined to the arbitrated finding IDs** (plus forced cross-references and the revision log) + one ledger row per arbitrated ID citing the ruling and date — these are **arbitration entries**, so the driver may write them directly when no author spawn is running (a stage blocked mid-flight, or the lean path); they record the user's rulings, not design content | Driver **scope-checks the diff against the arbitrated IDs** — recipe: map each hunk of `git diff --no-index -U0 vN vN+1` to its nearest preceding markdown heading and compare that section set against the arbitrated findings' sections (plus declared forced cross-refs); drift beyond them → re-run the spawn. Then → G2 under arbitration authority; the cap stands — no further external rounds |
| G2 | **Human gate: approval** — of the **reviewed** version | User | Converged `design-vN.md` + `ledger.md` | Approval, or change requests classified by the driver: **editorial** (no change to decisions, interfaces, stages, or contracts) → applied at stage 7 and logged; **material** → stage 4 (or G1 if framing) | Reject → abort or return to G1 |
| 7 | Finalize & land | Author role (fresh spawn), then driver — **lean path:** with zero approved editorial edits and zero pending accepted-editorial `minor` fixes, skip the author spawn; the driver lands mechanically and the ACCEPTED status-header swap is a logged editorial edit, not design content | Approved doc + approved editorial edits + accepted-editorial `minor` fixes from the ledger | Design doc landed at the repo's durable design location; **landing checklist:** (a) land `intake.md` beside the design, or fold its content in where that location constrains siblings, so the pruned run dir leaves no dangling citation; (b) **repoint every run-artifact citation** (`ledger.md`, `external-review-r<n>.md`, the run-dir intake path) to the landed files — authors cite live run artifacts knowing finalize repoints them; (c) land `ledger.md` and the final `external-review-r<n>.md` verbatim beside the design (`run-artifacts.md` § Retention); (d) close `status.md` with the final per-tier dispatch count; (e) prune the run dir per retention policy | Landing commit per the target repo's git workflow |

Loop shape: stages 4–6 iterate; the rest is linear. Sequencing
invariant: **no version reaches G2 or lands without a reviewer verdict naming
it**, with two logged exceptions: edits explicitly classified editorial, and
stage-6a arbitration-mandated fixes (scope-checked by the driver against the
arbitrated finding IDs).

## Seeding from an existing doc

Re-authoring an existing design destroys provenance, so stage 1 has two paths:

**Two checks, not one — a seed can be genre-shaped and still not cover the run's
declared scope.** Run the *structural* check below, then a **completeness** check:
does the seed carry normative content for every gap `intake.md` § Scope declares?
Conflating them sends the panel to re-report gaps stage 0 already enumerated.

- **Structural pass + completeness pass** → mechanical copy (below).
- **Structural fail, completeness pass** → reshape to the genre contract.
- **Completeness fail** (either way) → the author's brief carries **both**
  obligations: preserve every ruled decision verbatim in substance, *and* write
  the declared scope gaps as new normative content. The verbatim protection
  attaches to what has been **ruled**, not to the document's silences.

- **Structural checks pass** (genre sections present, `## Alternatives considered`
  non-empty): copy the existing doc to `design-v1.md` **mechanically, with no
  author spawn**, and log the deviation. Zero dispatches.
- **Structural checks fail:** spawn the author scoped to *restructure to the genre
  contract, preserving all content verbatim*. That is a reshaping, not a redraft.

Record the seed in `status.md` (`flags: [seeded-from-existing-draft]`) so a later
reader knows v1 was not loop-authored.

## Derived-artifact register (stage 0)

`intake.md` names every artifact that derives from this design and would go stale
the moment review changes it — task briefs, migration/path maps, roadmap status
lines, downstream specs — each with the action that regenerates it after G2.
Author spawns are **barred from touching them**, so the review payload stays one
document.

Regenerate them from the accepted version rather than hand-patching:
**regenerating them exercises corners no review round touches**.

## Gate return from the panel

Apply the framing-change rule at index time, not only when the author trips over
it during revision: the lenses have already enumerated the fork in their
`suggested_fix` fields, so the driver can see it before spending a dispatch.

**When the panel's findings admit resolutions that differ in scope, constraints,
or the selected alternative, return to G1 before dispatching the revision** —
strictly cheaper than letting the author pick and then bouncing at G2 with a
spent revision. Present each candidate resolution with its scope effect stated,
record the ruling in `status.md` in a table mirroring the original G1 record, and
hand the revision brief the ruling as settled rather than as an option.

## Default and full panels

The lean shape is the default; the full panel is earned by evidence from the
run, not chosen at intake. Lean = **stage 1b** whenever the intake records
domain content (the lean shape cuts execution-review cost, never design review),
**stage 2** as the single risk lens (`critical-thinker`, project-agnostic and
always available), and **stage 4** as one external round. Write
`internal-review-index.md` even over a single lens — over
`internal-review-risk.md` and `internal-review-domain.md` where stage 1b ran —
because two lenses can disagree, and the conflicts section is the index's
valuable part. Both gates, the ledger, convergence, and the arbitration/stage-6a
exit are the same in every shape.

**Promotion (lean → full):** the first `blocking` finding from any reviewer,
non-convergence after the one external round, or a fired round-2 trigger
promotes the run — the driver spawns the architecture and repo-fit lenses on
the current version, extends the index, and lifts the external cap to 2. The
driver records `variant: lean|full` and any promotion event in `status.md`.
