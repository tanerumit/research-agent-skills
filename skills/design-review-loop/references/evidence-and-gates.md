# Evidence and gates

Three stage-0 obligations and one handoff obligation, all aimed at the same
failure: a loop that reviews *prose* while the facts, the method, and the gates
it depends on go unchecked. Load at stage 0, and again at the stage-7 handoff.

Stage semantics: `stage-contracts.md`. Grading and closure:
`findings-and-closure.md`.

## Evidence register (stage 0, refreshed at G1)

`intake.md` carries a register of the **empirical premises the design leans on**
— every claim about the repo, the data, or an external store whose falsity would
change a decision. One row each:

| Premise | Source | Exact observation | Precision | Reproduction | Confidence |

Rules:

- **Record the measured delta, never an unqualified identity claim.** "The two
  regions are identical" is not an observation; "max |Δ| = 4e-7 deg over 5
  vertices, compared at 6 dp" is. An identity claim with its tolerance suppressed
  is the one premise class no reviewer can check.
- **Independent reviewers do not give independent evidence.** Every reviewer
  inherits the draft's premises, so a shared false premise survives model
  diversity intact — two vendors agreeing tells you nothing about a fact neither
  re-measured. The register, not the panel, is what protects against this.
- Where a premise is expensive to settle, record it as a **hypothesis with the
  observation that would settle it**, and let a reviewer price the uncertainty
  rather than inherit a guess.

### Premise dispositions (stage 1b)

The register is not only a record; it is the domain lens's checklist. Where
stage 1b runs, the domain reviewer receives the register and returns one
disposition per row:

- `supported` — the observation as recorded justifies the premise for this
  design's purpose;
- `contested` — the premise is wrong, or right only under a condition the
  design does not state → a finding, graded on consequence;
- `untestable as stated` — the row records a belief rather than an
  observation → a finding naming the measurement that would settle it, so the
  author or driver can take it before the next round.

Rows still `contested` or `untestable` after a revision are settled in the
scoped delta pass before G2 (`SKILL.md` § Operating Rules), which names the
measurement that closes each — a premise no one has settled is a feasibility
probe that has not been run, and it never needs a whole-document round.

## Domain-content flag (stage 0)

`intake.md` records whether the design carries **domain-scientific content**:
a method choice, a physical or statistical assumption, a data treatment
(aggregation, bias adjustment, gap filling, resampling), an uncertainty claim,
or a validation claim about a modelled or measured quantity. Set it by content,
not by repo: a scheduler refactor in a hydrology repo may carry none, and a
"pure plumbing" change that alters what a downstream statistic sees carries it.
`yes` makes stage 1b mandatory in every shape of the loop and briefs the
external round as a domain referee; `no` waives stage 1b with the reason logged in `status.md`, and
the settled-framing block tells the external reviewer to omit that lens. When
in doubt, set `yes` — one lens dispatch is cheaper than a converged design that
answers the wrong question.

## Framework-feasibility probes (stage 0/1)

A mechanism whose feasibility depends on **framework execution semantics** —
what the scheduler deletes, when it re-runs, what a lifecycle hook guarantees —
gets one probe and a recorded result, not a paragraph of prose. Prose review
cannot refute "the job revalidates the existing output and skips"; a five-line
experiment can.

Probe candidates: caches and skip-on-valid paths, resume and idempotence claims,
"no-op by design" behaviour, anything asserting an absence (no network, no
re-download, no job).

## Gate materialization (stage 0)

List every gate the design's migration or validation plan cites. For each,
verify **it can execute today**, and record the verdict:

- **Runnable** — name the command.
- **Needs a pre-change artifact** (a reference tree, a snapshot, a recorded
  baseline): create it **before the first implementation commit**. A comparison
  gate cannot be applied retrospectively — the steps that land before the
  snapshot exists are permanently ungateable.
- **Runnable but thin** — state what it does not cover, and either widen it or
  carry the gap to G2 as an accepted risk with its consequence named. A gate
  known not to cover the thing being restructured is a false green, and it costs
  full price every time it runs.

## Claim → falsifier at the handoff (stage 7)

Design convergence is not implementation assurance: a converged design has been
argued, not executed. The handoff to `task-brief` therefore carries, for **each
runtime property the accepted design claims**, the observation that would
falsify it and the command that produces it — see `task-brief` § Validation,
which owns the rung schedule.

