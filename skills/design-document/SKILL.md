---
name: design-document
description: >
  Use to create or revise a durable design specification or decision record:
  method specs, software or architecture designs, workflow/capability specs,
  and ADRs. Applies when design rationale and contracts must outlive the
  implementation. Not conversational assessment or independent
  challenge of a design (design-exploration), implementation
  assignments (task-brief), or current-state references, READMEs, method
  explanations, and tutorials (software-documentation).
theme: workflows
version: v0.14.0
---

# Design Document

## Scope

Write down a design so that a later reader can implement it, assess it, or revisit it: its purpose, its contract, the alternatives, the consequences, and how it will be validated. The skill covers proposed methods, systems, workflows, and the record of a decision.

## Non-Goals

- Investigating a problem or resolving intent, and an independent challenge of a design: `design-exploration`.
- Explaining a method that is already implemented, and maintaining current references: `software-documentation`. Equations or scientific rationale alone do not make a page a design.
- A bounded implementation assignment: `task-brief`.
- Where the document lives and how a draft is promoted: `project-system`.
- Authoring a role or a skill: `role-design`, `skill-design`.
- Authorizing implementation. That belongs to the user and the host's instructions.

## Rules

1. **Never invent facts.** State assumptions and unresolved choices. A required value that is unknown is a labelled placeholder.
2. **One authoritative contract.** Reuse the existing design for the same subject. Create a companion only for a distinct reader, lifecycle, or standalone contract, and link shared content instead of copying it.
3. **Keep three states apart:** proposed, approved, and implemented. Approval of one choice does not approve the whole design, and a planned test is not evidence.
4. **An editorial revision must not change the contract.** Formulas, schemas, units, defaults, invariants, interfaces, and acceptance criteria stay as they were unless the change is recorded as a change of meaning and goes through the governing approval.
5. **The design stands without the conversation.** A reader gets the contract and its essential caveats from the document alone.
6. **The user's agreement is not scientific validation,** and the author's own review is not an independent review.

## Procedure

1. **Establish the reader and the existing record.**
   - Read the request, the relevant implementation, earlier decisions, and the repository's document conventions.
   - Reuse requirements and authorization that are already settled; do not ask for them again.
2. **Choose the document type and load its reference.**

   | The subject is | Load |
   |---|---|
   | A software system, service, schema, or module boundary | The common contract below is enough |
   | A scientific or computational method | `references/method-spec.md` |
   | An operational or agentic process | `references/workflow-spec.md` |
   | The choice itself, as a decision record | `references/decision-record.md` |

   A subject that spans types takes the applicable content in one document.
3. **Place it.**
   - Follow repository policy first. A draft owned by a task sits in the task's working area; otherwise draft at the intended destination under draft status.
   - Record status and date in the local metadata convention. Use Git for revision history unless a reader needs an explicit log.
   - A milestone that must stay as it was is frozen and linked to its successor; `software-documentation` describes the lifecycles.
4. **Write the decision before the detail.**
   - Open with the proposed outcome, why it is needed, what changes, and what the user receives.
   - Then give the common contract and the content from the loaded reference.
   - For a consequential change to settings, commands, outputs, or file layout, or a long design that needs a reading order, load `references/user-facing-design.md`.
5. **Revise under rule 4.**
   - Condense or rewrite explanation freely while keeping its meaning.
   - Compare every normative statement with the previous version.
   - Keep cited decision identifiers, and fix affected links when content moves.
   - Keep review findings and their dispositions in a table or the revision record, not as transcripts in the body.
6. **Verify and deliver** with the checks below.

## Common design contract

Cover each item at the depth needed to implement or assess the design. This is content to include, not a heading template.

- Purpose, scope, affected users, constraints, and observable success criteria.
- Current behaviour and the proposed change: owners, boundaries, inputs, outputs, interfaces, invariants, and failure and recovery behaviour.
- Assumptions with their evidence, unresolved choices, and consequential limitations.
- Credible alternatives, including keeping the current approach; the reasons for the choice and the conditions that would favour another. If constraints leave no real alternative, say which.
- Benefits, costs, risks, and compatibility and migration obligations.
- Validation that could disprove the design's claims: the checks, the evidence required, the acceptance criteria, and what is left to implementation or to domain review.
- Decision status, sources, and material revision history.

## Verification

- The design answers its reader's question without the conversation.
- Sources, equations, parameters, and dependencies are real or marked unresolved, and requirements agree across sections.
- The validation addresses the behaviour the design claims.
- Structural content was checked against the actual producers and consumers, not against another hand-kept list.
- Changed links, identifiers, and metadata resolve, and placement follows local policy.
- The checks in the loaded reference pass.

## Output

Give the document's path and status, the consequential decisions, the validation it needs, and what remains open: placeholders, unresolved assumptions, what was not inspected, and residual risk.

## References

- Specifying a scientific or computational method: `references/method-spec.md`
- Specifying an operational or agentic process: `references/workflow-spec.md`
- Creating, revising, or consolidating a decision record: `references/decision-record.md`
- Documenting a structural or user-facing change, or giving a long design a reading order: `references/user-facing-design.md`
