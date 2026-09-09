# Roles and recovery

Which agent runs each responsibility, on which model tier, and what to do when a
stage fails or the loop will not converge. Load at run start to fix the bindings,
and whenever a stage breaks or the external round cap is reached.

Stage execution: `stage-contracts.md`. Grading and closure:
`findings-and-closure.md`.

## Role bindings

| Responsibility | Binding |
|---|---|
| Driver / orchestrator | The **interactive main-loop session** under `workflow-driver` (runs on Opus); orchestrates, gates, indexes, checks convergence; never writes design content. Orchestration is a session responsibility, not a spawned role — it owns the human gates and cross-session state a subagent cannot hold. The per-project author binding below (e.g. `cst-architect`) is a **worker** role, not the orchestrator |
| Author (draft, every revision, finalize) | Per-project role binding chosen at run start via `agent-routing` — a domain architect role where the repo has one (e.g. a CST repo → `cst-architect`); fallback: a generic agent given the `design-document` contract and repo orientation in the handoff |
| Internal lens: scientific & methodological soundness (stage 1b, pre-G1; only when `intake.md` records domain content) | A domain role chosen at run start via `agent-routing` — the role a domain peer reviewer would hold for this design (e.g. `model-validator` for a model-output or validation design, `cst-architect` for a stress-test pipeline, `academic-reviewer` for a method contribution), loading `claim-evaluation`. Prompt: judge the design as a domain reviewer would, with the framing **provisional** — is the method appropriate to the question, data, and decision context; do the governing physical or statistical assumptions hold for this system; is uncertainty carried or discarded; can the validation plan falsify the design's claims; what would a domain referee reject. Disposition every row of the evidence register (`evidence-and-gates.md` § Premise dispositions). Rate a wrong or unjustified method `blocking` — "would produce wrong results" is the domain lens's clause of the severity contract |
| Internal lens: risk & assumptions | `critical-thinker` — adversarial prompt: refute framing, surface unstated assumptions, stress dismissed alternatives |
| Internal lens: architecture & internal consistency | Project domain role where one exists, else a generic agent with the lens prompt |
| Internal lens: repo fit & conventions | Project language/engineering role (e.g. `python-engineer` review mode), else generic + lens prompt |
| External reviewer | Headless `codex exec` (GPT) executing the run's immutable brief — the brief carries the review contract; runtime and model tier are execution details |

Model tiers — **Opus default, Fable on the judgment that matters** (scarce
quota). Driver and all spawned workers (author, lenses, revisions, finalize)
run on Opus. Fable has two claims, in order: **(1) the stage-1b domain lens** —
the one dispatch whose reasoning quality decides whether the design answers
the right question, and the step the owner ranks above every execution check;
**(2) a revision spawn** that answers an external review which **re-raised a
prior-round finding or faulted the resolution of one** (a defect in the fix
for finding X counts as re-raising X; "prior round" includes the internal
panel) — model diversity applied exactly where Opus's revision failed to
satisfy the reviewer. Per-spawn, never per-finding. External tier may drift — its
value is vendor diversity. Log per-tier dispatch counts in `status.md`
(`dispatches: {opus, fable}`); the Fable count is the quota meter.

## Classifying a failed spawn

The escalation ladder in `SKILL.md` assumes the failure is *retryable*. Classify
first — two of these three classes make a plain re-dispatch a guaranteed repeat,
and spending rungs on a guaranteed repeat buries the real cause under attempt
noise.

| Class | Signature | Rung to take |
|---|---|---|
| **Retryable transport** | stream timeout, transient 5xx, connection reset; the deliverable is absent or truncated mid-write | The ladder as written: same-thread resume → fresh re-dispatch → owner choice |
| **Resource exhaustion** | spend limit, quota ceiling, rate limit; the error names a *limit*, not a fault | **Stop and surface to the owner.** A resume consumes the same exhausted resource and fails identically. Preserve the partial, record what is missing in `status.md`, and wait for the limit to clear or the owner to raise it — then resume the partial in place |
| **Stall** | the spawn wrote its mandated skeleton, then stopped with no further file progress, and returned without error | **Change something before re-dispatching.** Re-sending an identical brief is by construction the same experiment. Change the input set (a stale path, a lapsed identifier reservation, a contradictory constraint), the environment (checkout location, branch freshness), or the author binding — then dispatch, and record in `observations.md` what was changed |

Only a stall that survives a *changed* dispatch has earned the owner-choice rung.

**Driver authorship is a logged deviation.** When the user authorizes it at the
third rung, stop the in-flight agent first (single-writer), confine edits to that
stage's exact scope, and record the deviation in three places: the doc's revision
log, a `status.md` flag, and `observations.md`.

**Resume a partial in place rather than restarting it.** Skeleton-first means a
died spawn usually leaves usable work on disk. Inventory what is there, check it
against the stage's scope rule, and brief the next spawn to *finish* it — naming
what is already done, what remains, and what it must not touch. Re-authoring
already-accepted content spends a dispatch and reintroduces drift the scope check
then has to catch.

**Re-verify the run's environment on any resume**, not just its artifact set: a
run paused across days can wake in a stale checkout, on a branch far behind
trunk, or holding an external identifier reservation (an ADR number, a version, a
slug) that another change has since taken. The artifact reconcile in
`run-artifacts.md` checks the run dir against the stage log; it does not check
any of these.

## Failure modes and recovery

| Failure | Recovery |
|---|---|
| `codex exec` unavailable / auth expired | Pause and report. User choices: fix auth and resume (preferred), or a second independent same-vendor review clearly labeled single-vendor in `status.md` and the doc's revision log |
| No convergence at the external cap (1 round; 2 once promoted) | Human arbitration: present surviving findings + both sides' rationale from the ledger, **plus the driver's own verification of each finding's factual premise against the target repo** (below); user ruling is final and logged; then → stage 6a when any ruling mandates a fix, else G2 |
| Author rejects a `blocking` finding | Immediate arbitration — the run does not proceed past the current stage until the user rules |
| Reviewer output won't reduce to the schema, or verdict contradicts findings | One re-dispatch citing the schema/consistency rule; then the driver structures it in the index (original preserved verbatim) and treats the verdict as `revise`, noting the degradation in `status.md` |
| Review invalidates the G1-approved alternative or reframes the problem | Material framing change → return to G1 with a driver summary of what changed and why; review rounds pause until re-approval |
| Run abandoned mid-loop | `status.md` is the resume source; reconcile against artifacts on disk (`run-artifacts.md`) and re-run any stage with missing or unrecorded outputs |
| Design doc outgrows single-agent context | Split into sub-designs, each with its own smaller run; the parent doc becomes an umbrella with links |

### Verifying a finding's premise before arbitration

At the cap, the surviving findings are by construction the ones where author and
reviewer disagreed or talked past each other — so the ledger is the **least**
likely place for the deciding fact to already exist. Relaying two rationales can
therefore launder a stalemate into an owner decision.

Before presenting each surviving finding, check its factual premise against the
target repo, and present that as a third input beside the two rationales. State
explicitly whether the finding describes a **pre-existing condition** or a
**regression the design introduces** — the two read very differently to someone
ruling, and reviewers routinely frame the former as the latter.

This does not breach the driver's "never writes design content" rule: checking a
factual premise is not authoring, and the ruling stays the user's.
