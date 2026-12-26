---
name: task-brief
description: >
  Use when the user asks for a task brief, implementation brief, assignment
  brief, task pack, handoff brief, or a copy-ready prompt for another agent.
  Invoke when authorized future work needs a written assignment for another
  agent, contributor, or session. A request to implement a change or to
  output an actual patch is execution, not a request to write a brief. Not
  for design rationale (`design-document`), ordinary task tracking
  (`project-system`), or implementation itself.
theme: workflows
version: v0.9.0
---

# Task Brief

## Scope

Write a bounded assignment that an agent or contributor can execute without the conversation that produced it. This skill defines the brief's content and delivery.

`project-system` decides whether a separate saved file is needed, where it goes, and where progress is recorded. `agent-routing` owns delegation, `testing-policy` owns check selection, and `git-workflow` owns commit boundaries. Use `design-exploration` first when the intent or outcome is still uncertain; an authorized exploratory task may proceed within its stated bounds. Use `design-document` when a future reader needs the design decision itself, not merely because the task is complex.

A request to produce a patch is implementation: make the actual change, and do not answer it with a brief.

## Rules

1. **Size the brief to what the executor lacks.** Every brief states the outcome, the scope and constraints, the work, and acceptance. Beyond those, include what the executor cannot get from the repository: what the result is for, what is already established or ruled out, and where the difficulty lies. Leave out what they can read for themselves. A small assignment can be a few sentences, with no empty headings or placeholder fields. For writing work, state the content and the style rule that governs it, and leave labels, headings and wording to the executor unless the user fixed them; a brief that asks for new summary or framing text also says to check it like any other new statement.
2. **Label scope by its authority.** Keep three kinds apart:
   - *Explicit restrictions:* quote or cite the user or project authority that forbids or requires a surface.
   - *Inspected likely surfaces:* files or components found so far, given as starting points. Necessary callers, tests, and nearby docs stay in scope within the authorized outcome, and generated outputs are changed through their owning tools.
   - *Unknowns:* material inputs the executor must inspect or ask about. A verified count or inventory carries its date and producing command; an unverified estimate is labelled provisional.
3. **Write a stop only where one exists.** A brief pauses the executor for an unresolved decision, an authority boundary, a verification blocker, or a checkpoint the user set, and names the authority needed to resume. Dependent steps and commits continue under the existing authorization.
4. **Keep one brief and one progress surface.** Dependent phases go in a compact ordered list inside the same brief. Write separate phase briefs only when phases are handed off independently or exceed one session's context. Progress stays in the existing task record; a phase list in a brief is navigation.
5. **Set checks at the change's risk.** Record the checks that `testing-policy` and the project's rules select, with exact commands where known. For a consequential runtime claim, state a falsifier: the observation that would disprove the claim and how to produce it. This matters most for scientific meaning, cache hits, no-op or zero-network assertions, compatibility, and results expected to change. Carry over any checks or falsifiers a reviewed design deferred to implementation. A brief for future work describes checks to perform and does not claim they passed. When a commit hook or landing gate already runs a slow check, name that run as the check and ask only for targeted checks by hand, so the executor does not run the same suite twice per step.
6. **Verify what you name.** For a board assignment that produces scratch, name the canonical task scratch path and confirm the executor can access it. Resolve missing access before assigning a write boundary. Check paths and commands against the repository when it is available, and mark a material input as unknown when it cannot be checked. The same holds for every factual premise the work rests on: that a file belongs to a set, that an anchor to protect exists, who owns a surface. Tell the executor to stop and report when a premise proves false. Name a runtime, role, or model only when the user or project prescribes it or the handoff cannot work without it.

## Procedure

1. Identify the outcome and the existing task record. Deliver the brief inline or into that record by default. Save a separate file only when the user asks for one or `project-system` finds that a future reader, session, or handoff needs it.
2. Choose the shape:
   - One outcome, even with several steps: one brief.
   - A prompt to paste into another agent: load `references/inline-prompt.md`.
   - Phases handed off independently, or a durable multi-phase program: load `references/master-brief.md`.
3. Write the brief. A saved or substantial brief uses the four sections below; a small one merges them into prose.

   ```markdown
   ## Outcome
   What the user should be able to do or observe, and what it is for.

   ## Scope and constraints
   Explicit restrictions; likely surfaces found by inspection; material unknowns.

   ## Work
   Concrete changes, what is already established, and the hard part.
   A compact ordered phase list only if phases depend on each other.

   ## Acceptance and verification
   Observable completion and the selected checks, including falsifiers.
   ```

   When the repository's dispatch tool reads the role, landing scope or check command from the brief, include its declaration block in the form that tool documents, so the dispatch needs no separate flags.

   Add non-goals, dependencies, or a handoff pointer when leaving them out would mislead the executor. When the deliverable's form is not obvious, name it: modified files in the workspace, an apply-ready diff, a validation report that lists commands and observed results, or a stated combination.
4. Run the check below, then return the brief, or its saved path, together with any unresolved context or risk that affects execution.

## Check

Reread the brief as the executor, holding nothing but the brief and the repository. They should be able to start, tell when they are done, and tell what not to touch. Where an answer depends on something only this session knows, put it in the brief.

## References

- How do I write a prompt the user will paste into another agent? `references/inline-prompt.md`
- How do I brief phases that are handed off independently, or a worker in one? `references/master-brief.md`
