# Feedback Output Contract

Use this reference when the requested output is evaluative feedback about a non-code writing deliverable.

## Purpose

`feedback` is an assessment artifact. It identifies strengths, weaknesses, gaps, risks, or improvement opportunities in a writing deliverable.

`feedback` is not the revised document.

## Inputs

Besides the shared inputs in `SKILL.md`, identify:

- `Review purpose`
  - Why the review is being performed.
- `Review focus`
  - Which quality dimensions should receive attention.
  - Distinction: purpose is why the review is happening; focus is which dimensions to prioritize.
- `Related revision`
  - Optional. Use when feedback is paired with or follows a revision.

## Review Method

Read in two passes, in this order:

1. **Argument and structure pass.** Judge the document as a whole: is the central claim identifiable, is the evidence sufficient for it, does the section order serve the reader, does each section deliver what its heading promises?
2. **Line-level pass.** Judge clarity, flow, tone, and grammar — only in sections that survived pass 1.

Skip line-level comments on any passage whose pass-1 problems will force a rewrite; flag the structural problem instead. Line-editing a paragraph that must be rewritten wastes the author's attention and buries the real issue.

### Severity calibration

- **Major** — blocks the document's purpose for its audience: an unsupported or unidentifiable central claim, missing evidence for a load-bearing statement, structure that hides the contribution, content pitched at the wrong audience or register, a factual or logical error a reader would act on.
- **Minor** — local and non-blocking: wording, transitions, paragraph unity, formatting, grammar. A minor issue changes how smoothly the reader gets there, not what the reader concludes.

When in doubt, ask: would fixing only this issue change the document's outcome with its intended reader? Yes → major; no → minor.

### Evidence rule

Anchor every major finding to quoted text, a section name, or a line/paragraph location. A finding that cannot be pinned to the document is generic writing advice — cut it or restate it against a specific passage.

### Focus dimension tests

Apply the dimensions selected under `Review focus`; each has a concrete test:

- **argument quality** — the central claim is identifiable in one sentence, supported, and proportionate to the evidence offered.
- **evidence and citation support** — every load-bearing claim carries a source, and the cited source actually supports the claim as stated.
- **structure and organization** — the section order serves the reader's questions; headings predict their content; nothing essential arrives too late.
- **clarity and flow** — sentences parse on first read; transitions carry the logic; each paragraph makes one point.
- **tone and audience fit** — register matches the venue; hedging matches the certainty of the evidence; terminology matches the reader's vocabulary.
- **grammar and language** — mechanics, agreement, tense consistency, spelling.
- **requirement coverage** — each criterion in the governing brief, terms of reference or call maps to where the document answers it, or is named unmet.

## Review Purpose Examples

- diagnostic critique
- readiness check
- post-revision validation
- gap analysis
- audience alignment review

## Output Rules

- Lead with the most important issues first.
- Separate major issues from minor issues when that distinction matters.
- Keep comments actionable and tied to the document, not generic advice.
- Preserve author intent where possible.
- Do not rewrite the whole document inside the feedback artifact.
- Short examples of improved wording are allowed, but feedback should remain evaluative.
- Disclose consequential inferred criteria near the start; routine feedback needs no criteria declaration.

## Suggested Header

Use this optional header only for a retained review package whose reader needs the metadata. Omit it for routine conversational feedback.

```text
Title:
Date:
Project:
Assignment file:
Target document:
Audience / venue:
History mode:
Review purpose:
Review focus:
Related revision:
```

## File Output Convention

Unless the surrounding workspace defines a different rule:

- use Markdown as the default format
- prefer a stable, descriptive filename over ad hoc names like `final` or `latest`
- if the feedback belongs to a specific project workspace, follow that workspace's local naming and placement rules

Example pattern:

- `<project-or-document-slug>.feedback.md`

## When Feedback Is Paired With Revision

If the task asks for both feedback and revision:

- keep the feedback concise
- focus on the issues that materially explain the revision
- avoid duplicating the full revised text inside the feedback section

## Recommended Shape

Use a structure like:

1. Scope note
2. Key strengths
3. Major issues
4. Minor issues
5. Priority next actions

Compress or expand this shape based on the complexity of the document.
