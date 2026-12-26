---
name: design-exploration
description: >
  Use to explore a proposed feature, workflow, tool, or analysis, or to assess
  the design of an existing system. Trigger when scoping a change, auditing a
  design, comparing alternatives, drawing boundaries, or asking whether
  something is over-engineered or could be simpler, and when the user asks
  for an independent, adversarial, external, or cross-vendor design review.
  Not routine diff review (code-review), research ideation
  (scientific-exploration), or a durable specification (design-document).
theme: workflows
version: v0.1.0
---

# Design Exploration

## Scope

Reach an evidence-grounded understanding of a design problem and a recommendation for what to keep or change. The starting point is an existing system, a proposed change, or both. The skill supplies a way of reasoning; it does not supply a reviewer persona or permission to delegate.

## Non-Goals

- A design and rationale that must outlive the conversation: `design-document`. When the deliverable is already a design document, write it there and explore only the unsettled choices.
- An implementation assignment for another agent: `task-brief`.
- Reviewing a diff: `python-discipline` or `r-discipline`, or `/code-review` where the runtime offers it. New research directions: `scientific-exploration`.
- Judging a scientific or methodological claim: `claim-evaluation`. Name the domain evaluation a design needs; do not claim this exploration supplies it.
- A fully specified implementation request needs no exploration first.

## Rules

1. **Assessment is read-only.** Inspect files and run checks that change nothing. Recommend additions, changes, and removals without making them.
2. **A request to assess does not authorize implementing.** Continue into implementation only under an explicit authorization, and then follow that work's own rules.
3. **Inspect before asking.** Never ask the user what the files can answer.
4. **Keep four things apart:** what was inspected, what the user stated, what is assumed, and what is unanswered. Say what was not inspected.
5. **A recommendation is not an agreement, and an agreement is not an approval.** Silence and repository evidence grant neither.
6. **Keeping an adequate design unchanged is a valid result.** Do not manufacture findings or alternatives to fill a quota.
7. **Reopen a settled choice only for new evidence** or a change in the user's direction.

## Working style

Infer the style from the request; do not offer a menu.

- **Interactive:** follow the user's questions and priorities. Use short rounds with one consequential question at a time, and offer the options with their tradeoffs when the answer space is known. Keep inspecting between questions.
- **Autonomous:** deliver a complete assessment or proposal. State assumptions and make recommendations conditional on them. Ask only when missing information blocks useful progress.
- **Mixed:** investigate independently and keep dialogue for the consequential open choices.

## Procedure

1. **Establish the decision.**
   - Reuse the user's purpose, constraints, success criteria, and earlier decisions.
   - Separate independent decisions; they do not need separate documents.
2. **Inspect.**
   - Read the relevant implementation, documentation, interfaces, and existing decisions.
   - Establish current behaviour and who consumes it before proposing a replacement.
   - For a substantial system, trace one representative journey from the user's action through inputs, transformations, and handoffs to the output.
3. **Find what matters.**
   - In an existing system, look for hidden coupling, unclear ownership or meaning, unnecessary complexity, fragile assumptions, silent failures, and poor testability or reproducibility.
   - In a proposed change, test whether the framing covers the real users, constraints, and success criteria.
   - Tie each issue to its consequence, and label it as an observed defect, a plausible risk, or a preference. Put first what could change the decision.
4. **Compare options where a real choice remains.**
   - Set the simplest sufficient approach against the compelling alternatives, including keeping the current system.
   - Give the benefit, the burden on the operator, the implementation risk, and the maintenance cost.
   - For a structural change, name the affected producers and consumers, what is added, replaced, or retired, and the naming, defaults, compatibility, and migration consequences.
   - Follow local conventions unless evidence supports changing them.
   - For a consequential public setting or file layout, show a before-and-after view the owner can inspect while it can still change the design; `design-document` has the format.
5. **Resolve or bound the open choices,** in the working style above.
6. **Check the recommendation.**
   - Test it against the purpose, the constraints, and the representative journey.
   - Look for contradictory requirements, ambiguous interfaces, failure and recovery paths, and scope beyond the intended work.
   - State observable success criteria and proportionate validation. For analytical work, add the material assumptions, the uncertainty, and the domain checks required.
   - Say what would overturn the recommendation.

When the user asks for an independent review of the design, or a choice that is expensive to reverse is still unsettled after step 4, load `references/independent-challenge.md`.

## Output

Scale to the request; an interactive reply covers the current decision without repeating the whole assessment.

- Purpose and scope.
- Findings in priority order, each with its evidence.
- The recommended approach and its consequential tradeoffs.
- Assumptions and open choices, and what is agreed and what is approved.
- Validation needs and the next action.

Inspection is evidence about the design, not proof of how it behaves when run. Leave unresolved choices visible; do not turn them into confirmed requirements.

Keep one-session work in the conversation. Keep a decision log only when the user asks, or a future reader, an unresolved decision, a handoff, or an evidence requirement needs one; then load `references/decision-log.md`. A log must not grow into a second specification.

## References

- Getting an independent, adversarial, external, or cross-vendor review of a design: `references/independent-challenge.md`
- Keeping or continuing a decision log: `references/decision-log.md`
- Tracing the techniques adapted from the predecessor scoping skill ([@vincent-brainstorming-2026](references/bibliography.md#^vincent-brainstorming-2026)): `references/bibliography.md`
