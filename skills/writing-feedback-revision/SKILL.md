---
name: writing-feedback-revision
description: >
  Use when reviewing, revising, editing, or giving feedback on non-code
  writing deliverables — manuscripts, reports, briefing notes, concept notes,
  memos, proposals, documentation prose. Trigger on "review my draft", "give
  feedback on this section", "revise this memo", "tighten this text", or
  "address reviewer comments". Not for authoring new manuscript prose
  (scientific-writing), citation mechanics (citation-management), formal
  peer-review judgment (academic-reviewer role), or code review (r-developer /
  python-engineer review modes).
theme: writing
version: v0.2.0
---

# Writing Feedback / Revision

## Scope

Router skill for two post-execution writing artifacts on non-code deliverables:

- `feedback` — evaluative review of a writing deliverable.
- `revision` — improved version of a writing deliverable.

Covers any prose deliverable: manuscript sections, reports, briefing notes, concept notes, memos, proposals, and documentation prose (voice, tone, per-sentence wording). Authority covers the review method and the artifact contracts; document-format tooling and citation mechanics stay with the skills named in Non-Goals. Roles that produce writing (e.g. `academic-writer`, `policy-brief-writer`, `academic-reviewer`) may load this skill for its feedback and revision contracts.

## Non-Goals

- Authoring or structuring **new** prose — `scientific-writing` owns the argument spine and drafting. This skill critiques or revises a draft already written.
- Formal pre-submission peer-review **judgment** (recommendation, major/minor concerns report) — the `academic-reviewer` role owns that deliverable and may load this skill for the feedback-artifact format.
- Citation mechanics — bibliography audits, key validation, reference formatting — `citation-management`.
- Code reviews, code patches, or software implementation — the `r-developer` / `python-engineer` roles in review mode.
- `.docx` / `.qmd` file mechanics — the `docx` and `quarto` skills own format tooling; this skill produces the content they apply.

## Router

| Mode | Artifact produced | Reference |
|---|---|---|
| `feedback-only` | Evaluative feedback, no rewriting | [`references/feedback.md`](references/feedback.md) |
| `revision-only` | Revised document, no separate feedback | [`references/revision.md`](references/revision.md) |
| `feedback-plus-revision` | Concise feedback that justifies the revision, then the revised document | both references |

When the user request is ambiguous, ask once: feedback, revision, or both?

## Inputs to identify before producing output

- **Assignment file** — the instructions / criteria in force for this pass. If none exists, infer the criteria from the user request and **state explicitly that they were inferred**, not provided.
- **Document** — the deliverable being reviewed or revised.
- **Audience / venue** — who the document is for and where it lands (journal, funder, ministry, internal). When unstated, infer from the document and say so; audience fit cannot be assessed without it.
- **Constraints** — length limits, required sections, preserved passages, format requirements.
- **History mode** — set explicitly:
  - `ignore-history` (default) — assess on its own.
  - `consider-prior-feedback` — incorporate earlier review comments.
  - `consider-full-history` — consider prior versions and prior feedback together.
  - When the request references prior feedback or reviewer comments, default to `consider-prior-feedback` instead and state the switch.

## Storage

Default: keep the three artifact kinds conceptually separate wherever the work lives — assignment criteria with the project material, feedback with review material, revisions next to the canonical working draft as the next versioned document.

In a `jobs/<project>/` writing workspace, that maps to:

- Feedback → `jobs/<project>/materials/feedback/`
- Assignment artifacts → `jobs/<project>/materials/task-packs/`
- Revised deliverables → project root, as the next versioned document.

## Operating rules

- Keep feedback and revision **logically separate** even when both are requested.
- Do not disguise revision as feedback or feedback as revision.
- Never invent assignment criteria, facts, citations, or review history.
- If the assignment file conflicts with the user request, follow the user request and state the override.
- If the document cannot be adequately reviewed because key context is missing, name what's missing and proceed with a bounded review — do not fabricate certainty.
- Match the deliverable's format tooling: hand `.docx` output to the `docx` skill (tracked changes where feasible) and `.qmd` output to the `quarto` skill; produce plain Markdown only when no source format governs.

## Workflow

1. Identify the mode (feedback / revision / both).
2. Identify the assignment file, or note that criteria were inferred.
3. Identify the document, its audience/venue, and any constraints.
4. Set history mode explicitly.
5. Load the matching reference file(s) and follow the artifact-specific method, format, and constraints.
6. Run the verification checks below before delivering.

## Verification

- Feedback: every major issue is anchored to quoted text or a named location; severity follows the calibration rubric in `references/feedback.md`; inferred criteria are flagged near the start.
- Revision: citations and their claims survived intact; no claim is stronger than the source draft supports; stated constraints (length, preserved sections, format) are met; the fidelity rules in `references/revision.md` were applied.
- Both: the artifact matches the requested mode — no unrequested rewriting inside feedback, no unrequested critique wrapped around a revision.
- After meaningful redesign of this skill itself, hand off to `skill-maintenance` for a verification review.

## Output

Deliver the artifact(s) for the requested mode, then state: which criteria governed the pass (assignment file or inferred), the history mode used, where the artifact was stored, and residual risk — anything the review or revision could not verify (unchecked facts, missing context, constraints that conflicted). A pass with no residual risk says so explicitly.

## References

- [`references/feedback.md`](references/feedback.md) — load for `feedback-only` or the feedback half of `feedback-plus-revision`: review method, severity calibration, output contract.
- [`references/revision.md`](references/revision.md) — load for `revision-only` or the revision half: fidelity rules, voice and tone, output contract.
