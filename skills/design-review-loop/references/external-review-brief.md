# External review brief — canonical template

Instantiate this once per run as `review-brief.md` in the run dir (fill the
`<...>` slots). The file has **two halves with different lifetimes**, and
conflating them is what makes a brief go stale mid-run:

- **The review contract** — role, lenses, evidence burden, output contract — is
  **immutable for the run**. Every external round executes the same contract, so
  round-to-round differences come from the design, not a drifting prompt.
- **The settled-framing block** is **run state, refreshed at every dispatch**
  from the gate records in `status.md`. Gates keep ruling while the loop runs, so
  a block frozen at instantiation is false by the second round.

Three slots are inherently per-round and are **filled at dispatch, not in the
file**: the round number `<n>`, the concrete latest `design-vN.md` path (with the
round-conditional ledger/index block applied per the dispatched round), and the
settled-framing block. Write the instantiated brief with those marked "filled at
dispatch"; the contract half is immutable. The same severity/verdict contract
(§ Output contract) is also handed to the internal lens reviewers.

**Refresh the settled-framing block against `status.md` before every dispatch,
and re-read the task paragraph for facts a ruling has since changed** (a commit
count, a scope statement, a selected alternative). Sending a brief the driver
knows to be false spends a capped round on re-litigating decisions the owner has
already made — the failure the block exists to prevent.

Dispatch mechanics — empty-stdin `codex exec` invocation, `--sandbox
read-only` preflight, `-o` capture, transcript redirect — belong to
`workflow-driver` (codex adapter); this file owns only the review contract.

The severity definitions and verdict-consistency rule embedded in the
template mirror `findings-and-closure.md` § Severity definitions, which is
canonical — when either changes, update both together.

---

```markdown
# External review brief — <design name>, round <n>

## Role

You are an independent external design reviewer from a different model family
than the author. You did not write this design and owe it no deference — no
deference to the author, to earlier rounds, or to earlier approvals. Your
value is adversarial pressure: challenge the method, the framing, feasibility,
and completeness. Do not copyedit prose.

## Task

Review exactly one document:

- `<absolute path to the latest design-vN.md>`

<one-paragraph orientation: what the design is for, in neutral terms — do not
argue for it. State facts a gate ruling may have changed (commit count, scope,
selected alternative) in a form that stays true, or refresh them at dispatch>

**Settled framing — out of scope for your review.** <filled at dispatch from
every gate ruling recorded in `status.md` to date — G1, any gate return, and any
arbitration. List each ruling in one line, by content rather than by question ID,
since the ID grammar in `status.md` need not match the design's own numbering.>
Do not spend findings arguing these should have been decided differently; **do**
raise a finding if a ruling creates a downstream inconsistency in the document,
or if the document's implementation of a ruling does not actually satisfy it.

<round 1: omit the block below — clean-room round>
<round ≥ 2:>
Also read, after forming your own view of the design:

- `<path to ledger.md>` — dispositions of every prior finding
- `<path to internal-review-index.md>` — the internal panel's findings

**Regression duty:** verify that findings marked resolved are actually
resolved in this version, that no accepted fix introduced a new defect, and
that rejections' rationales hold. Re-raise anything that fails — your earlier
findings may be withdrawn only by you, here.
</round ≥ 2>

## Authority boundary

Read-only. Read the files listed above; you may skim files the design
directly cites if needed for context, but do not read broadly through the
repository and do not modify anything.

## Review lenses (in priority order)

<domain content = yes: you are the independent domain referee — apply lenses
1, 2, and 5 only; a second model family is spent here on the judgment where
reasoning quality decides the outcome>
<domain content = no: apply lenses 2–5>

1. **Scientific and methodological validity** — is the method appropriate to
   the question, the data, and the decision it serves; do the physical,
   statistical, or modelling assumptions hold for this system; is uncertainty
   carried through or silently discarded; can the stated validation falsify the
   design's claims? A design that executes flawlessly and answers the wrong
   question, or rests on an assumption that does not hold here, is `blocking`.
2. **Operational feasibility** — would this design work as specified?
   Ambiguous contracts, unimplementable steps, missing inputs, undefined
   behavior.
3. **Failure modes missed** — realistic ways the designed system degrades
   that the design does not cover.
4. **Over-engineering** — components whose cost exceeds their value in this
   repo's context; simplifications that lose little.
5. **Gaps** — anything a design of this genre should cover and doesn't.

## Evidence burden

Every `blocking` or `major` finding must state an observable consequence —
what fails, degrades, or costs — not a preference. Cite the design section it
targets. A verdict of `approve` may not coexist with any `blocking` or
`major` finding.

## Output contract (mandatory)

Return ONLY a markdown document with this structure — no preamble:

    ## Verdict
    verdict: approve | revise | reject
    doc_version: <the design-vN.md you reviewed>

    ## Findings
    ### ext<n>-<seq>  [blocking | major | minor]
    - section: <design heading the finding targets>
    - finding: <one-paragraph claim>
    - rationale: <why it matters — observable consequence>
    - suggested_fix: <concrete change, or "none">

Severity calibration: `blocking` = the design as specified would fail,
produce wrong results (including: rests on a domain assumption that does not
hold for this system or data, or answers a question other than the one posed),
or cannot be implemented; `major` = meaningful
degradation, cost, or risk with a clear fix; `minor` = worth noting, author's
discretion. List findings in severity order, blocking first. Aim for the
findings that matter; do not pad. If the design is sound, say so — an empty
findings list with `verdict: approve` is a valid review.
```
