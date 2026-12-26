---
name: software-documentation
description: >
  Use when authoring, reviewing, or restructuring project documentation:
  READMEs, scientific method pages, technical notes explaining a maintained
  tool, task guides, troubleshooting, tutorials, vignettes, teaching notebooks,
  maintainer guides, convention references, current architecture or
  operational references, and documentation-site structure. Trigger when a
  reference is bloated, stale, or mixes current and historical content, or
  when splitting one. Not for manuscript architecture (scientific-writing),
  notes commissioned to deliver analysis (report-writing), design rationale
  (design-document), agent instructions (project-instructions), or empirical
  model validation.
theme: writing
version: v0.2.1
---

# Software Documentation

## Scope

Documentation for a maintained project and its tools, for the people who learn, use, and maintain it. That includes convention and operations references that are not about code, such as a repository's contributor rules. The writing role owns the deliverable; this skill supplies the method for each kind of page.

## Non-Goals

- A research manuscript: `scientific-writing`. Do not impose novelty claims or IMRaD on a method page.
- A technical note commissioned to deliver an analysis: `report-writing`.
- Proposed designs, alternatives, and decision records: `design-document`. A brief reason beside a current rule stays here.
- `AGENTS.md` and other agent instruction files: `project-instructions`.
- Where a document lives and which lifecycle a project assigns it: `project-system`.
- Rendering, navigation, and citation syntax: `quarto`. Bibliography mechanics: `citation-management`. Markdown and diagram mechanics: `markdown-mermaid-writing`.
- Exhaustive function, class, schema, or API reference: generate it from the source with the project's documentation tool. This skill covers the prose that links to it.

## Choose the page type

Start from the reader's question. A page has one primary purpose; link to the others at the point of need instead of mixing them.

| The reader asks | Page type | Load |
|---|---|---|
| What is this, and where do I start? | README | `references/readme-authoring.md` |
| How do I learn this by doing it once? | Tutorial, walkthrough, vignette, teaching notebook | `references/tutorial-authoring.md` |
| How do I finish this task, or recover from this failure? | Task guide, troubleshooting | `references/task-guides-and-troubleshooting.md` |
| How does the method work, and when can I trust it? | Method page, technical note on a maintained tool | `references/method-pages.md` |
| What is the current rule, structure, or operation? | Maintainer guide, convention, architecture, or operational reference | `references/maintained-references.md` |
| How do the pages fit together? | Site structure, versions, deprecations | `references/site-structure-and-lifecycle.md` |

A page that seems to need two rows is two pages, or one page with a link. A setup page that readers follow once is a task guide; the table of settings it leads to is a reference.

Two references apply across page types. Load `references/plain-language-for-domain-readers.md` when user-facing readers are domain practitioners who run scripts but do not develop software. Load `references/revising-a-documentation-set.md` for a revision that spans several pages.

## Rules for every page

1. **Fix the reader and the supported version first.** Choose the level of detail from the decision the reader has to make.
2. **Point to the authority; do not copy it.** Commands, schemas, defaults, and inventories stay authoritative in the code, tests, or configuration that produces them. Explain meaning, relationships, and consequences, and link to the exact contract.
3. **Describe what is true now.** Replace superseded text in place. Dated updates, review narration, and old-and-new descriptions side by side do not belong in a current page; `references/history-and-supersession.md` says where history goes.
4. **Claim only what the evidence supports.** Keep implemented, evaluated, illustrative, and planned behaviour distinct. An accepted proposal is not implemented behaviour, and a successful run is not validation. A fix, a number, or a statement about speed enters user documentation only with evidence: a remedy copied from developer notes is unverified until someone ran it, and one that changes a security setting needs the owner's approval.
5. **Keep exact things exact.** Commands, paths, keys, identifiers, units, and tolerances are reproduced precisely wherever a reader acts on them.
6. **Verify in proportion to the change.** Check changed claims against their source, resolve changed links, and confirm in a tracked document that each link target is itself tracked (`git ls-files`). `testing-policy` sets how far to run examples; do not rerun an expensive model for a wording change.

## Review

For reviewing a page or a reader journey, checking accessibility, or producing an HTML comparison of documentation edits, load `references/documentation-review-and-accessibility.md`. For an explicit staleness audit of a maintained reference, use the audit section of `references/maintained-references.md`.

Offer these handoffs when they apply; they are not a required sequence: the `academic-researcher` role for a substantial evidence gap, `critical-thinker` for a bounded critique of assumptions, `model-validator` for empirical adequacy, and `academic-reviewer` for a manuscript-style review of a substantial note.

## Output

Return the documentation with links to its sources. State what changed, the checks performed, the evidence reused, and what remains unverified. Never present a placeholder, a planned analysis, or an unexecuted example as established.

## References

- Writing or restructuring a README: `references/readme-authoring.md`
- Teaching a reader by doing it once (tutorial, walkthrough, vignette, teaching notebook): `references/tutorial-authoring.md`
- Writing a task guide or troubleshooting page: `references/task-guides-and-troubleshooting.md`
- Explaining how a method works and when to trust it: `references/method-pages.md`
- Writing, splitting or auditing a current-state reference: `references/maintained-references.md`
- Placing historical material, or retiring a document: `references/history-and-supersession.md`
- Planning navigation, reader journeys, versions, or deprecations: `references/site-structure-and-lifecycle.md`
- Reviewing a page or reader journey, or checking accessibility: `references/documentation-review-and-accessibility.md`
- Writing for domain practitioners who do not develop software: `references/plain-language-for-domain-readers.md`
- Revising several pages together, or renaming or moving pages: `references/revising-a-documentation-set.md`
