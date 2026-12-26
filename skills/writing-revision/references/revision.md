# Revision Output Contract

Use this reference when the requested output is a revised version of a non-code writing deliverable.

## Purpose

`revision` is a transformation artifact. It produces an improved version of the writing deliverable.

`revision` is not primarily a critique artifact, even when prior feedback informed the rewrite.

## Inputs

Besides the shared inputs in `SKILL.md`, identify:

- `Revision purpose`
  - Why the revision is being done.
- `Revision focus`
  - Which dimensions the revision should prioritize.
- `Related feedback`
  - Optional but recommended when the revision responds to a review artifact.

## Fidelity Rules

These hold at every revision level, from light edit to structural rewrite:

- **Claim strength is fixed.** Tightening prose must not upgrade a claim — "may reduce" stays "may reduce", not "reduces". Strengthen a claim only when the assignment or feedback explicitly asks and the cited evidence supports it; flag the change in the changes summary.
- **Citations travel with their claims.** Every citation key or reference stays attached to the claim it supports through the rewrite. Moving a claim moves its citation; a citation disappears only when its claim does. After restructuring, check that no citation now sits against a different claim than it did.
- **Author voice is preserved by default.** Keep the author's register and characteristic phrasing unless tone is an explicit revision focus. Fix errors and unclear passages without flattening the document into generic prose.
- **Technical precision outranks smoothness.** Do not simplify away qualifiers, conditions, units, or uncertainty language that carry meaning. A sentence that reads better but says less is a regression.
- **Cuts follow a priority order.** When meeting a length constraint, remove redundancy and low-value material first; hedges and evidence go last, and only with a note.
- **Preserve stable content the user asked not to change.**
- Do not claim to have verified facts or citations unless that verification was actually performed.

## Comment-driven revisions

When revising against reviewer or stakeholder comments, retain each relevant point's identifier and map it to an addressed, explicitly declined, or unresolved disposition. Explain declined points and identify what would resolve open ones. Group duplicate or related comments only while retaining the mapping from every original point to its disposition.

For every claimed completed manuscript edit, resolve the point to an actual change and its location in the revised document. Distinguish proposed changes from applied edits. A request needing new analysis, experiments, or evidence stays unresolved or proposed until completion is supported; writing a response does not complete the underlying work.

Check the mapping for omissions before delivery. Keep it internal for clean-copy revisions; expose it when a response letter, response table, or retained artifact needs that traceability.

## Voice and Tone

When tone, voice, or per-sentence wording is the revision focus:

- Match register to the audience/venue: formal-precise for journals and funders, plain and directive for briefs and memos, task-oriented for documentation.
- Calibrate hedging to evidence: confident where the support is strong, explicitly qualified where it is not — never uniform caution or uniform confidence.
- Keep terminology consistent: one term per concept throughout; define at first use when the audience needs it.
- Prefer concrete subjects and active constructions; let a passive stand when the actor is unknown or irrelevant.

## Revision Purpose Examples

- improve clarity and flow
- strengthen argumentation
- align with target audience
- incorporate review comments
- prepare next submission draft

## Revision Focus Examples

- grammar and language
- structure and organization
- evidence and support
- concision
- tone and positioning
- fact-check and strengthen

## Output Rules

- Produce the improved document as the main output.
- Keep the revised writing separate from any explanatory notes.
- If the user asks for both revision and feedback, the revision remains the primary artifact.
- Disclose consequential inferred criteria briefly; a routine edit needs no criteria declaration.

## Format Routing

- Preserve the deliverable's source format. For `.docx` documents, hand the revision to the `docx` skill — with tracked changes where feasible; for `.qmd`, follow the `quarto` skill's editing policy.
- Use Markdown as the working format only when no source format governs the deliverable.

## Suggested Header

Use this optional header only for a retained review package whose reader needs the metadata. Omit it for routine revisions and clean-copy output.

```text
Title:
Date:
Project:
Assignment file:
Source document:
Audience / venue:
History mode:
Revision purpose:
Revision focus:
Related feedback:
```

## File Output Convention

For requested separate-copy output, unless the workspace defines a different rule:

- prefer stable versioned names over names like `final`, `latest`, or `revised-final`
- if the revision belongs to a specific project workspace, follow that workspace's local naming and placement rules

An edit-in-place or tracked-change request does not require a new versioned file.

Example patterns:

- `<project-or-document-slug>.v1.1.md`
- `<project-or-document-slug>.revision.md`

## Revision Modes

The revision may range from light editing to substantial restructuring. State the intended level when it affects expectations:

- light edit
- substantive edit
- structural rewrite
- fact-check and strengthen

## Recommended Shape

Use one of these patterns:

- `revised document only` when the user wants clean output
- `revised document + brief scope note` when consequential assumptions or limits need to be stated
- `revised document + concise changes summary` when material changes need explanation or a summary is requested

Avoid surrounding the revised document with long justification unless the user explicitly asks for it.

## Scope Note And Changes Summary

If you include a brief scope note, keep it short and functional. It should state:

- any consequential assumptions about the criteria
- the intended level of revision, such as light edit or structural rewrite
- any important constraints or preserved sections

For material changes or a requested response summary, add a concise changes summary after the revised document, unless the requested format specifies another order. Feedback-driven work alone does not require one. Focus on material changes, for example:

- structural reorganization
- strengthened claims or transitions
- removed repetition
- audience or tone adjustment
- response to major review concerns
