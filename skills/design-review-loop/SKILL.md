---
name: design-review-loop
description: >
  Use when a non-trivial design change or new-direction feature in a complex
  project repo needs a reviewed design before implementation. Trigger when the
  user says design review loop, reviewed design, adversarial design review,
  external design review, cross-vendor GPT review of a design — or unprompted
  when a change alters architecture, module boundaries, or data contracts
  across multiple tools. Not design-document (doc structure), design-scoping
  (pre-draft intake), design-audit (existing code), code-review (diffs), or
  workflow-driver (dispatch mechanics).
theme: process
version: v0.16.1
---
# Design review loop

## Scope

The canonical spec and driver procedure for a bounded author/reviewer revision
loop that turns a change request into an **accepted, self-contained design
doc**: an author agent drafts, an internal lens panel and an external
cross-vendor reviewer (GPT via headless `codex exec`) press on the draft, and the
loop exits on convergence — a reviewer-approved version plus a closed findings
ledger — never on a fixed round count. Two human gates (framing, approval) bound
it. Runs execute in the target project repo with file-backed state, driven from
the interactive session under `workflow-driver`.

## Role boundary

This skill owns the loop contract, never the authoring persona. Stages execute
through role-bound agents; bind each one per run from
`references/roles-and-recovery.md` § Role bindings rather than encoding a
persona here.

## Non-Goals

- Implementation of the accepted design — hand off to `task-brief`.
- Design-doc structure, genres, and file placement — `design-document` owns
  the contract; the author loads it every spawn.
- Pre-draft intent exploration — `design-scoping` (loaded by the driver when
  the scoping dialogue fires at intake).
- Spawn/continuation/gate/`codex exec` mechanics and resume discipline —
  `workflow-driver`.
- Routine fixes, refactors with an obvious shape, single-module features —
  no loop; design directly.
- Review of existing code or diffs — `design-audit`, `code-review`.

## Entry criteria

Invoke only when at least one holds; otherwise skip the loop entirely:

- the change alters architecture, module boundaries, or data contracts across
  more than one tool/stage of the repo;
- the work is a new direction with no existing pattern in the repo to extend;
- the user explicitly asks for a reviewed design.

## Operating Rules

- Run the loop from the interactive session: orchestrate, gate, index, and
  check convergence — never write design content.
- **Spawn the author fresh for every stage it owns**, handing it exactly the
  author input set (`references/stage-contracts.md`) and never conversational
  memory. Treat a spawn that asks for missing context as a self-containment
  failure: fix the doc, not the prompt.
- **Classify a failed spawn before picking a rung**
  (`references/roles-and-recovery.md` § *Classifying a failed spawn*): only a
  *retryable* transport error earns the ladder — (1) same-thread resume, (2)
  fresh re-dispatch, (3) pause for the user's choice, including **authorized
  driver authorship**. Treat exhausted quota and a silent stall as cases where a
  plain re-dispatch is a guaranteed repeat. Log every rung; resume partials in
  place.
- **Bar reviewers from editing the design:** the author owns every revision and
  dispositions **every original finding ID** in the ledger before the next round.
- **Capture reviewer outputs verbatim as immutable artifacts** and aggregate only
  by index — group duplicates, never delete or re-grade — keeping cross-lens
  contradictions with both readings intact, because disagreement marks where the
  design is under-determined.
- **Check facts, never author:** before arbitration, verify each surviving
  finding's premise against the repo and grade it **pre-existing condition or
  regression**.
- **Check convergence mechanically, immediately after each external review,
  before any edit:** verdict `approve` with zero blocking/major findings on the
  named `doc_version`, plus ledger closure. Send the reviewed version to G2
  **unchanged**. Treat editorial-classified edits as the only unreviewed change
  needing no delta check; route every other path to G2 through the scoped pass
  below.
- **Halt the run for arbitration on a rejected `blocking` finding**; ratify a
  rejected `major` at G2.
- **Review every version that reaches G2 — by a full round, or by a scoped pass
  over its delta.** Whenever a version reaches G2 without a verdict naming it — a
  stage-6a arbitration revision, or a revision whose round 2 was waived — run a
  **scoped verification pass** over its **delta** first: one reviewer, or one
  feasibility probe per new mechanism, confined to the changed decision IDs.
  Settle new decision IDs and evidence-register premises still `contested` or
  `untestable` here rather than by a second round.
- **Review the design before reviewing its execution.** Where stage 0 records
  that the design carries **domain-scientific content** (a method choice, a
  physical or statistical assumption, a data treatment, an uncertainty or
  validation claim), run a fourth lens — **scientific & methodological
  soundness**, bound to a domain role with `claim-evaluation`
  (`references/roles-and-recovery.md` § Role bindings) — over v1 **before G1**
  (stage 1b), so the human gate approves a method that has already been pressed
  on rather than locking it as settled framing first. Index and ledger its
  findings like any lens's, give it the evidence register as input, disposition
  every premise (`references/evidence-and-gates.md`), and run it in every shape
  of the loop. Waive the stage with a logged reason only for a design without
  domain content.
- **Treat design convergence as argument, not implementation assurance** — a
  converged design has been argued, not executed. Register the design's empirical
  premises at stage 0; hand `task-brief` a falsifier per claimed runtime property
  at stage 7 (`references/evidence-and-gates.md`).
- **Return the run to G1 on a material change** to problem, scope, constraints,
  or the selected alternative, at any stage and before review continues —
  including at index time, when the panel's findings admit scope-divergent
  resolutions (`references/stage-contracts.md` § Gate return from the panel).
- **Treat one external round plus its revision as the floor, and dispatch round 2
  on evidence.** Fire it on exactly two triggers: a `blocking` fix that changed a
  *mechanism*, or a rejected `blocking`/`major`
  (`references/findings-and-closure.md` § Round 2) — both need a reviewer's
  judgment, never the author's own account. Waive the round when neither fires,
  logging both triggers as checked, and cover the delta with the scoped pass.
- **Hold the cap — 2 rounds once promoted — and route to human arbitration
  rather than silent acceptance.**
- **Run Opus by default and spend Fable on the judgment that matters** (scarce
  quota): driver and every spawned worker on Opus. Give Fable's first claim to
  the **stage-1b domain lens** — the one dispatch whose reasoning quality decides
  whether the design answers the right question — and its second to the revision
  spawn answering an external review that **re-raised a prior-round finding or
  faulted the resolution of one**; per-spawn, never per-finding. Bindings:
  `references/roles-and-recovery.md` § Role bindings. Log per-tier dispatch
  counts in `status.md`, reporting only figures the runtime returned.
- **Run the lean shape by default and let the full panel be earned.** Carry the
  domain lens (stage 1b, where it applies), the risk lens (`critical-thinker`),
  and one external round; keep gates, ledger, convergence, and arbitration the
  same in every shape. **Promote to full** on any `blocking` finding,
  non-convergence after the one round, or a fired round-2 trigger: spawn the
  architecture and repo-fit lenses on the current version and lift the external
  cap to 2 (`references/stage-contracts.md` § Default and full panels).
- **Keep a process log:** append skill and process friction to `observations.md`
  the moment it appears — an ambiguous stage contract, a spawn asking for missing
  context, a reviewer schema failure, a resume that reconciled wrong. Record
  process notes only, never design content. Leave this skill unchanged for the
  whole run (one version per run keeps results attributable) and graduate
  observations after it ends.
- **Record the per-tier dispatch count as you go**
  (`references/run-artifacts.md` § `status.md`).

## Stage index

Load `references/stage-contracts.md` § Stage table before executing any stage —
it is the normative contract for every row below, and this index is a map, not a
spec.

| # | Stage / gate | Owner | Output |
|---|---|---|---|
| 0 | Intake | Driver (user in the `design-scoping` dialogue where it fires) | `intake.md` with the derived-artifact and evidence registers, domain-content flag, and gate-materialization check (`references/evidence-and-gates.md`); run dir and `status.md` (`references/run-artifacts.md`) |
| 1 | Draft v1, or seed from a named design (§ Seeding from an existing doc) | Author (fresh spawn) under `design-document` | `design-v1.md` |
| 1b | Domain review, pre-G1 — on domain content, else a logged waiver | Domain lens loading `claim-evaluation` | `internal-review-domain.md`, presented at G1 |
| G1 | Human gate — framing | User | Approved problem, constraints, decision criteria, provisional alternative |
| 2 | Internal lens panel, run once | Risk lens by default; driver indexes | `internal-review-<lens>.md` plus `internal-review-index.md` with its conflicts section |
| 3 | Revision r1 | Author (fresh spawn) | `design-v2.md` + ledger rows |
| 4 | External round *n* | `codex exec` on the run's brief (`references/external-review-brief.md`) | `external-review-r<n>.md` |
| 5 | Convergence check | Driver | Converged → G2 unchanged; not converged → stage 6; at the cap → arbitration |
| 6 | Revision r*n*+1 | Author (fresh spawn) | `design-v(N+1).md` + ledger rows, then the round-2 trigger check |
| 6a | Arbitration revision | Author (fresh spawn); driver scope-checks the diff | `design-v(N+1).md` confined to the arbitrated IDs + ledger rows |
| G2 | Human gate — approval | User | Approval, or change requests classified editorial or material |
| 7 | Finalize & land | Author (fresh spawn), or driver alone on the lean path | Landed design with `intake.md`, `ledger.md`, and the final external review verbatim; `status.md` closed; run dir pruned |

## Verification

- Run the driver's structural checks before each gate
  (`references/findings-and-closure.md` § Structural checks) — alternatives
  non-empty and every finding dispositioned per part are the two that fail most.
- Verify at stage 0 that every gate the plan cites can execute today, and that
  any gate needing a pre-change snapshot has one before the first implementation
  commit (`references/evidence-and-gates.md`).
- Check `status.md` against artifacts on disk on every resume, reconciling per
  `references/run-artifacts.md`; re-run any stage with missing or unrecorded
  outputs.
- Verify after every `codex exec` dispatch that the read-only intent held
  (`git status --short` in the target repo) per `workflow-driver`.
- Scan the landed design before committing for run-dir path prefixes
  (`design-runs/`) and unlanded artifact names (`internal-review-`) — a hit is
  a dangling citation the stage-7 repoint missed.
- Trigger a `skill-maintenance` score-only review after non-trivial edits to
  this skill; manifest and activation wiring belong to `brain-agent-system` in
  the brain checkout.

## Output

State the run slug and target repo, stage and round, gate outcomes, convergence
status (or surviving findings with severities), arbitration or waiver events, and
where the design landed.

## References

- `references/stage-contracts.md` — stage table, author input set, spawn
  discipline, gate copy, seeding, derived-artifact register, panel gate return,
  default and full panels. Load when executing a stage.
- `references/findings-and-closure.md` — severity, convergence, ledger rules,
  pre-gate structural checks. Load at the convergence check, when writing ledger
  rows, and before each gate.
- `references/roles-and-recovery.md` — role bindings, model tiers, failure modes,
  pre-arbitration premise verification. Load at run start, and when a stage
  breaks or the round cap is reached.
- `references/run-artifacts.md` — run directory layout, artifact ownership,
  verdict and ledger schemas, `status.md` manifest, resume reconciliation. Load
  at run start and on resume.
- `references/external-review-brief.md` — brief template: an immutable review
  contract plus a settled-framing block refreshed at each dispatch. Load at the
  first external round.
- `references/evidence-and-gates.md` — the stage-0 evidence register,
  framework-feasibility probes, the gate-materialization check, and the
  claim-to-falsifier handoff. Load at stage 0, and again at stage 7.
