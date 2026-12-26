# Phased implementation

Lifecycle: maintained-current.

Load when executing or resuming substantial implementation with dependent phases and meaningful integration checkpoints. Several steps alone do not qualify: routine work follows `workflow.md`'s inspect → change → validate → report path. Also load the execution-contract section before consequential public parameter, configuration, or file-layout changes, including single-phase work. A single executor is the default.

This reference owns phase advancement, recovery, and integration. It grants no additional authority and does not require a new design review, board item, agent team, or workflow engine. Existing project instructions and explicit run gates take precedence.

## 1. Establish the execution contract

Use the authorized request and any accepted design or implementation brief. Identify:

- the user-facing outcome and observable acceptance criteria;
- settled constraints, non-goals, and permitted changes;
- dependencies and unresolved decisions that could change the outcome;
- the evidence needed to demonstrate completion.

Do not reopen settled design choices without a changed premise or conflicting implementation evidence. Resolve material uncertainty about user behavior, scope, or scientific meaning before dependent work. Use `design-exploration` for unresolved intent, including an independent challenge of a consequential choice. Ordinary implementation choices within the contract remain the executor's responsibility.

### Make user-facing choices reviewable before implementation

Before implementing or dispatching work that fixes consequential public names, parameter/variable meanings, default or error behavior, configuration ownership, or file placement, inspect the affected user journey and show a concrete current versus proposed comparison. Load `design-document/references/user-facing-design.md` for the comparison content and presentation. This applies to new features as well as revisions. Code correctness alone cannot establish that the user-facing contract fits the owner's workflow.

Resolve material unsettled choices with the user before dependent implementation. An existing concrete user decision or explicit delegation of those choices satisfies this step; carry it forward without reconfirmation. A generic request to implement a feature does not settle an ambiguous public contract. Continue independent inspection, prototypes, and other authorized work while a decision is pending. Internal refactors, routine convention-following placement, and fully specified changes need no new approval step or standalone comparison artifact.

Carry settled choices and the review link into the existing design or assignment. If implementation evidence requires a material departure, present the affected before/after choice and resolve it before continuing that dependent work. Keep unaffected decisions and verification evidence; do not restart the whole review.

Use `task-brief` when assignments need durable scope and acceptance criteria. Its master-brief guidance owns phase briefs, dependencies, worker packets, and the phase index; do not create a competing plan format. Reuse an existing task record or phase index for execution state. Apply `workflow.md`'s admission gate before introducing tracking.

## 2. Choose verifiable phases

Each phase needs an outcome, dependencies, owned surfaces, and a completion check. Prefer the smallest increment that can demonstrate useful behavior or independently establish a prerequisite. A phase is not complete merely because its assigned files were edited.

Sequence by actual dependencies. Identify shared contracts and their consumers before partitioning work; assign one integration owner for shared changes. Distinguish local checks from checks that only become meaningful after integration. Keep uncertain downstream phases coarse until evidence makes their scope clear.

Delegate only when a substantial, separable assignment benefits from a specialist; apply `agent-routing` before dispatch. Multiple phases do not imply multiple agents. Follow host instructions and `git-workflow` for isolation and landing. Use `workflow-driver` only when operating a declared workflow requiring its runtime dispatch and durable run-state mechanics; preserve that run's gates.

## 3. Implement, verify, and advance

For each ready phase:

1. Inspect the current implementation and dependency evidence; confirm the planned scope still fits.
2. Implement within the contract and update affected callers and nearby documentation.
3. Apply `testing-policy` and project rules to select proportionate checks. Run the narrow checks that establish the phase's acceptance criteria; include a behavior example or falsifier where needed.
4. Integrate dependent changes before claiming checks against their combined behavior.
5. Update the existing record with completion evidence and the next action, then advance when dependencies and required gates are satisfied.

Continue autonomously within established authority. A phase boundary is not a new permission request. Follow existing Git checkpoint policy; neither every worker return nor every check needs its own commit.

## 4. Classify failures before retrying

| Evidence | Response |
|---|---|
| Local implementation defect; contract still holds | Diagnose, repair, and rerun affected checks. |
| Wrong dependency or phase scope | Replan affected remaining work and update its acceptance checks. |
| Missing tool, access, data, or external prerequisite | Resolve or record the prerequisite blocker. |
| Evidence contradicts accepted behavior or scientific assumptions | Revisit the affected design decision. |
| Choice exceeds authority or changes the user outcome | Ask for that decision; hold dependent work. |

Preserve verified work and continue independent authorized work when practical. Record why a replan is necessary and which prior evidence remains valid. Do not reset all phases because one boundary moved. An unavailable tool or permission is not a reason to recruit more reviewers or select a larger model.

Apply the host's no-progress circuit breaker. Before another attempt, identify the new evidence or changed hypothesis that makes it useful. If no retry limit exists, set a bounded diagnostic attempt budget for the blocker. On exhaustion, report evidence and the specific missing decision or prerequisite. Do not impose a fixed total agent-call cap on implementations with different amounts of legitimate work.

## 5. Review at meaningful risk boundaries

Independent review is required where the project or accepted plan requires it. Otherwise, use it only for a concrete unresolved risk that ordinary implementation checks cannot adequately resolve, such as scientific validity, compatibility across consumers, or consequential security behavior. Do not create an automatic reviewer panel or a review round after every phase.

Give a reviewer the relevant contract, bounded change, evidence, and specific questions. Separate acceptance failures from optional refinements. A preference does not become a blocking requirement without a connection to the contract or a demonstrated risk.

When review is warranted, default to one consolidated review, one repair pass, and targeted verification. Do not repeat a full review after a local repair. If a blocker survives, use the failure classification above; another review needs a specific changed risk or new evidence, not merely unresolved disagreement. User-facing choices return to the user rather than being settled through reviewer consensus.

Budget expensive integration checks at meaningful combined-change boundaries. Repeat them when later changes invalidate their evidence, or when project gates require it; do not repeat them per worker.

## 6. Resume and close against the outcome

At a durable checkpoint, keep the existing phase index or task record current: completed scope, relevant revision or work state, exact check results, unresolved issues, and one next action. Link to evidence instead of copying logs or previous reviews. Do not maintain a second status store alongside an authoritative workflow status file.

On resume, reconcile that record with actual Git state and artifacts before editing. Preserve unrelated work, distinguish interrupted changes from verified completion, and rerun only evidence made uncertain by intervening changes. Do not regenerate completed phases from the original plan.

Before closing, demonstrate the overall user-facing outcome across phase boundaries. Check affected consumer behavior, documentation, and any required scientific or integration evidence. Passing every local phase check is insufficient if the combined result misses the original acceptance criteria. Report remaining limitations honestly and use `workflow.md`, `todo-board`, and `git-workflow` for their respective closure and landing rules. Implementation completion does not authorize merge or publication.
