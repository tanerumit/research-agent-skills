---
name: writing-revision
description: >
  Use when reviewing, revising, editing, or giving feedback on non-code
  writing deliverables — manuscripts, reports, briefing notes, concept notes,
  memos, proposals, documentation prose. Trigger on "review my draft", "give
  feedback on this section", "revise this memo", "tighten this text", or
  "address reviewer comments". Not for authoring new prose (scientific-writing
  for manuscripts, report-writing for commissioned reports and
  proposals), citation mechanics (citation-management), formal peer-review
  judgment (academic-reviewer role), or code review (r-developer /
  python-engineer review modes).
theme: writing
version: v0.3.0
---

# Writing Revision

## Scope

Router skill for two post-execution writing artifacts on non-code deliverables:

- `feedback` — evaluative review of a writing deliverable.
- `revision` — improved version of a writing deliverable.

Covers any prose deliverable: manuscript sections, reports, briefing notes, concept notes, memos, proposals, and documentation prose (voice, tone, per-sentence wording). Authority covers the review method and the artifact contracts; document-format tooling and citation mechanics stay with the skills named in Non-Goals. Roles that produce writing (e.g. `academic-writer`, `technical-writer`) may load this skill for its feedback and revision contracts; the role still owns the deliverable.

## Non-Goals

- Authoring or structuring **new** prose follows the deliverable: use `scientific-writing` for manuscripts, `report-writing` for documents governed by a brief, terms of reference or call, and `software-documentation` for method explanations, task guides, guided learning and maintainer references. This skill critiques or revises existing drafts; preserve their genre rather than imposing manuscript structure. This skill owns feedback and revision fidelity, including during structural rewrites.
- Formal pre-submission peer-review **judgment** (recommendation, major/minor concerns report) — the `academic-reviewer` role owns that deliverable.
- Citation mechanics — bibliography audits, key validation, reference formatting — `citation-management`.
- Code reviews, code patches, or software implementation — the `r-developer` / `python-engineer` roles in review mode.
- `.docx` / `.qmd` file mechanics — the `docx` and `quarto` skills own format tooling; this skill produces the content they apply.

## Router

| Mode | Artifact produced | Reference |
|---|---|---|
| `feedback-only` | Evaluative feedback, no rewriting | [`references/feedback.md`](references/feedback.md) |
| `revision-only` | Revised document, no separate feedback | [`references/revision.md`](references/revision.md) |
| `feedback-plus-revision` | Concise feedback that justifies the revision, then the revised document | both references |

Infer the mode from the request and established context. Ask only when ambiguity would materially change the deliverable; do not reconfirm a clear request to revise.

## Inputs to identify before producing output

- **Criteria** — use the user request and any applicable assignment. Infer missing criteria only as needed, stating consequential assumptions; an assignment file is not required.
- **Document** — the deliverable being reviewed or revised.
- **Audience / venue** — use supplied context or infer from the document; state assumptions when they materially affect the revision or judgment.
- **Constraints** — length limits, required sections, preserved passages, format requirements.
- **History** — use the applicable context internally:
  - `ignore-history` (default) — assess on its own.
  - `consider-prior-feedback` — incorporate earlier review comments.
  - `consider-full-history` — consider prior versions and prior feedback together.
  - When the request references prior feedback or reviewer comments, select the `consider-prior-feedback` history mode. Explain the selected history only when it changes the result or resolves conflicting instructions.

## Storage

Keep feedback and revisions logically distinct. A conversational edit needs no files or storage report. For file work, follow the requested edit-in-place, tracked-change, or separate-copy convention and the project's placement rules; do not create a new versioned copy automatically.

## Operating rules

- Default to one focused feedback or revision pass against the request. Address material findings together, then verify affected claims and constraints. Further review needs a specific unresolved risk or an explicit request; stylistic preferences alone do not justify another loop. Preserve commissioned review criteria and required corrections.
- Keep feedback and revision **logically separate** even when both are requested.
- Do not disguise revision as feedback or feedback as revision.
- Never invent assignment criteria, facts, citations, or review history.
- Follow the user request when the assignment file conflicts with it, and state the override.
- Name what's missing when key context prevents an adequate review, and proceed with a bounded review — do not fabricate certainty.
- Use the deliverable's format tooling: hand `.docx` output to the `docx` skill (tracked changes where feasible) and `.qmd` output to the `quarto` skill; produce plain Markdown only when no source format governs.
- For Word revisions with embedded Zotero citations, load `citation-management` and the field-integrity contract in that skill's Zotero round-trip reference before editing.
- For comment-driven revisions, apply the completeness and change-traceability procedure in `references/revision.md`; keep its mapping internal unless the requested output needs it.

## Workflow

1. Identify the mode (feedback / revision / both).
2. Identify the governing request and any applicable assignment criteria.
3. Identify the document, its audience/venue, and any constraints.
4. Use the relevant draft and feedback history.
5. Load the matching reference file(s) and follow the artifact-specific method, format, and constraints.
6. Run the verification checks below before delivering.

## Verification

- Feedback: every major issue is anchored to quoted text or a named location; severity follows `references/feedback.md`; consequential inferred criteria are disclosed.
- Revision: citations and their claims survived intact; no claim is stronger than the source draft supports; stated constraints (length, preserved sections, format) are met; the fidelity rules in `references/revision.md` were applied.
- Both: the artifact matches the requested mode — no unrequested rewriting inside feedback, no unrequested critique wrapped around a revision.

## Output

Deliver the requested artifact first. For a small revision, the revised text alone is sufficient. Add concise notes only for material changes, consequential assumptions, unresolved evidence, or verification limits. For file work, identify the changed artifact. Do not append assignment, history, storage, or no-risk declarations unless required by the task or workspace contract.

## References

- Giving feedback (`feedback-only`, or the feedback half of `feedback-plus-revision`): [`references/feedback.md`](references/feedback.md)
- Revising the text (`revision-only`, or the revision half): [`references/revision.md`](references/revision.md)
