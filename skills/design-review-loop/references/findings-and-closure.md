# Findings and closure

How a finding is graded, dispositioned, and closed, and what the driver checks
before a gate. Load at the convergence check, when the author writes ledger rows,
and before each gate.

Stage execution: `stage-contracts.md`. Ledger and verdict schemas:
`run-artifacts.md`.

## Severity definitions

- `blocking` — the design as specified would fail, produce wrong results, or
  cannot be implemented. "Wrong results" includes a design that rests on a
  domain assumption which does not hold for this system or data, or that answers
  a question other than the one posed — the domain lens's clause.
- `major` — meaningful degradation, cost, or risk with a clear fix.
- `minor` — worth noting; author's discretion.

`blocking`/`major` findings must state an observable consequence, not a
preference. **Consistency rule:** a verdict of `approve` coexisting with any
`blocking` or `major` finding is invalid — the driver rejects it (one
re-dispatch, then treats the review as `revise`).

## Convergence

Both conditions required:

1. The latest external verdict is `approve` with zero `blocking`/`major`
   findings, and its `doc_version` is the version that proceeds.
2. **Ledger closure** — every `blocking`/`major` finding from *all* rounds
   (internal and external) is `accepted`-and-resolved in that version,
   `withdrawn` by its issuing reviewer, or adjudicated by the user.

## Round 2: fired by evidence, not by default

Round 1 plus its revision is the loop's floor. Dispatch a **second** external
round only when the revision leaves something a reviewer must judge; otherwise the
expensive instrument — a full re-review of the whole document — is replaced by a
scoped verification pass over the revision's delta.

Check both triggers after the stage-6 revision; **either fires round 2**:

1. **A blocking fix changed or introduced a mechanism.** A defective fix for a
   `blocking` finding is what round 2 demonstrably catches. Rewording, scope
   narrowing, and applying an owner ruling do not count — a changed *how* does.
2. **A `blocking` or `major` finding was rejected.** That needs a reviewer or the
   owner, never the author's own account of why the objection does not hold.

New decision IDs and evidence-register premises still `contested` or `untestable`
after the revision are enumerable, so they go to the scoped delta pass rather
than a whole-document round (`evidence-and-gates.md` § Premise dispositions).

**Neither fired → round 2 is waived.** The driver records the waiver in `status.md`
naming both triggers as checked, so the decision is auditable rather than silent,
and the waived version's delta still takes the scoped verification pass before G2
(`SKILL.md` § Operating Rules). The invariant is that no content reaches G2
unreviewed — not that every version earns a full round.

## Ledger rules

One append-only row per original finding ID (never per merged group); schema
in `run-artifacts.md`.

- `rejected` requires a rationale. Per-finding escalation: a rejected
  `blocking` finding triggers **immediate user arbitration** before the run
  proceeds; a rejected `major` is flagged in `status.md` and requires user
  ratification no later than G2.
- `withdrawn` is set only by the issuing reviewer in a later round, or by user
  arbitration.
- `deferred` is valid only for `minor` and must name where the item is
  tracked. Accepted `minor` fixes that are editorial may be applied at stage 7
  and logged; anything material waits for a reviewed round.
- Severity changes only via a logged ledger entry naming who changed it and
  why — never silently.
- **Disposition a multi-part suggested fix part by part.** When a finding's
  `suggested_fix` proposes several actions, the row adopts or rejects-with-reason
  **each** one; `accepted` on the finding as a whole certifies less than it
  appears to.

## Structural checks (driver, before each gate)

- Doc has the required sections for its genre (per `design-document`).
- Alternatives section is non-empty — a design without alternatives is an
  announcement; hard fail.
- Every original finding ID from every completed round has a ledger row, and
  every accepted multi-part fix has a disposition per part.
- No `blocking` finding is `deferred`; no rejected `blocking` is
  unarbitrated; no rejected `major` is unratified at G2.
- Version files are append-only (`design-v1..N` all present).
- Every verdict names a `doc_version` that exists, and states a verdict **inside
  the `approve | revise | reject` enum** — anything else is an unfinished review
  (§ Author input set, reviewer spawns), not a result.
- Any version reaching G2 without a verdict naming it — a waived round 2, a
  stage-6a arbitration revision — records its scoped verification pass and, for a
  waiver, a `round-2` block whose `fired` list is empty. A waiver claiming an empty
  `fired` list while a trigger demonstrably held is a hard fail, not a judgement
  call.
