---
name: scientific-writing
description: >
  Use when architecting, drafting, or substantially restructuring a research manuscript — the argument spine,
  single contribution claim, IMRaD or a fitting variant, and any section
  written as full-paragraph scientific prose. Trigger when contribution claim,
  IMRaD, CARS, C-C-C, funnel/hourglass, red thread, or
  full-paragraph-not-bullets appear. Not for citation mechanics, evidence
  search/PRISMA, routine prose revision, response letters, the .docx file, or
  peer review — use citation-management, literature-review,
  writing-revision, docx, or academic-reviewer.
theme: writing
version: v0.1.2
---

# Scientific Writing

## Scope

Authoring rules for the manuscript layer of a research paper: design the argument spine and single contribution claim, structure the paper in IMRaD or a named variant, write each section (abstract, introduction, methods, results, discussion) as full-paragraph scientific prose, and enforce topic-sentence and paragraph-flow discipline down to the sentence. The craft core is general; worked examples and voice tilt to climate-water research (hydrology, climate risk, adaptation, decision-making under uncertainty) on a Word plus Zotero toolchain. This skill owns what the paper argues, how it is structured, and how it reads — it stops at every neighboring artifact: the bibliography, the evidence base, the Word file, the figures, and the review of what was written.

This skill supplies craft to writing roles and direct drafting; the caller owns the deliverable. For a section or structural revision, load only the applicable craft references. Whole-paper architecture applies when the paper's argument is in scope. Proposal sections retain their call's structure and format; manuscript conventions do not override it.

For maintained software method pages and technical notes explaining a maintained tool, use `software-documentation`; for technical notes commissioned to deliver analysis, use `report-writing`. Manuscript conventions apply only to research papers.

## Non-Goals

- Use `citation-management` for bibliography mechanics and Zotero library exports/imports. For Word documents with embedded Zotero citations, load that skill's Zotero round-trip reference and its field-integrity contract before editing; bibliography validation does not verify those fields. This skill integrates citations into prose but does not validate bibliography entries or document fields.
- Use `literature-review` for systematic search, screening, appraisal, and PRISMA/ROSES accounting. This skill drafts the paper; PRISMA appears here only as a thin optional pointer for review papers, and the machinery stays with `literature-review`.
- Use `writing-revision` for feedback and revision fidelity. Pair it with this skill when substantially restructuring a manuscript's argument; routine edits need only the revision skill.
- Use `docx` for the Word file itself — headings, TOC, page numbers, tracked changes, find/replace, styling. This skill owns prose and structure; the handoff is at "put the drafted prose into the .docx."
- Use `data-visualization` for figure design craft, and `ggplot2` or `python-plotting` for the plotting code. This skill decides when a figure or table carries the argument and how prose references it; it produces no AI-generated schematics and mandates no graphical-abstract step.
- Use `academic-reviewer` for formal scholarly judgment and `academic-writer` for cover-letter prose and response letters. Reports, commissioned technical notes and whole proposals use `report-writing`; notes explaining a maintained tool use `software-documentation`. Follow supplied venue requirements; journal-fit advice or current requirements need verified venue evidence, not assumptions from manuscript craft.
- Preserve the chosen source format. Use `quarto` for `.qmd` mechanics and the supplied template for standalone LaTeX; this skill supplies manuscript craft, not a LaTeX build or venue-template service.

## Operating Rules

- Set a single contribution claim before drafting — one sentence the whole paper argues, ideally surfaced in the title; if a reader cannot summarize the paper in one sentence, the claim is not yet singular ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Use IMRaD as the default macro-structure and name the variant (review, methods/tool, modeling) when the content demands it, rather than inventing a bespoke order; the value of the standard structure is that readers find each type of information in its expected place ([@sollaci-2004](references/bibliography.md#^sollaci-2004)).
- Apply the context–content–conclusion (C-C-C) reveal order at every scale — paper, section, and paragraph — opening with context, delivering the new content, and closing on the conclusion to be remembered ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Build the argument as claims–reasons–evidence: every claim carries reasons a reader should accept it, every reason carries evidence, and plausible counter-claims are answered rather than ignored ([@booth-2016](references/bibliography.md#^booth-2016)).
- Open the introduction with the CARS moves — establish the territory, establish the niche (the gap), occupy the niche — and keep the territory move to the prior work that makes the gap visible, not a broad literature review ([@swales-1990](references/bibliography.md#^swales-1990); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Build the paper's shape as an hourglass: funnel the introduction from broad context down to the specific gap, and mirror it in the discussion, widening from the findings back out to significance ([@kotz-2013](references/bibliography.md#^kotz-2013); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Default to connected paragraphs for manuscript narrative. Preserve venue-required lists, structured abstracts, and other requested forms; an outline may remain bullets when requested.
- Set old, orienting information in each sentence's topic position and new, emphasis-worthy information in its stress position; keep grammatical subjects close to their verbs and express each clause's action in its verb ([@gopen-1990](references/bibliography.md#^gopen-1990)).
- Make characters the grammatical subjects and their actions the verbs; convert nominalizations back into verbs to restore agency and lift the reader's reconstruction burden ([@williams-style](references/bibliography.md#^williams-style); [@gopen-1990](references/bibliography.md#^gopen-1990)).
- Follow old-to-new flow (cohesion) and a consistent topic string (coherence) across a paragraph, and hold one point per paragraph, announced or resolved in a topic or concluding sentence ([@williams-style](references/bibliography.md#^williams-style); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Apply authorial effort in proportion to readership: concentrate on title, abstract, figures, and the outline that fixes the argument's logic, since the methods section is read least ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Treat C-C-C and OCAR narrative framing as a tuning choice, not a right-versus-wrong: default to C-C-C for a specialist archival paper (the patient reader), and use OCAR narrative tension where engagement is the binding constraint (the impatient reader); name the choice rather than mixing the two incoherently. Load `references/architecture-and-argument.md` for the trade-off ([@mensh-2017](references/bibliography.md#^mensh-2017); [@schimel-2012](references/bibliography.md#^schimel-2012)).

## Workflow

Apply these steps at the requested scale; section drafting need not reopen settled paper architecture.

1. Fix or reuse the argument. State the contribution claim and claims–reasons–evidence spine when architecture is in scope. Load `references/architecture-and-argument.md` for that decision.
2. Choose the structure and opening before drafting. For a whole paper, adopt IMRaD or the variant the content demands. Frame the opening for the reader and venue using the guidance above. For a section, reuse the settled framing unless changing it is part of the assignment.
3. Reuse an adequate outline. For new material, outline the key points in reading order. To restructure an existing draft, reverse-outline the affected paragraphs by writing one line on what each actually does. Find the first missing, repeated, or misplaced step in the argument and use it to decide which passages to move, merge, or rewrite. Keep citations with the claims they support. Load `references/section-playbook.md` for the relevant section.
4. For each headline empirical finding, note its source beside the outline point (a figure panel, table cell, or supplied result). Carry forward the metric, comparator, magnitude, uncertainty, and scope wherever they affect interpretation. If support is missing, narrow the claim to what the material supports or flag the gap.
5. Draft new passages and revise those identified by the reverse outline. Preserve effective prose elsewhere. Load `references/prose-craft.md` for paragraph flow and emphasis.
6. Verify the affected prose. Use citation and format skills when those tasks apply. A completed draft does not automatically start a separate revision or peer-review stage.

## Verification

- When paper architecture is in scope, check its contribution claim and how each section advances it.
- Check the strongest empirical wording in any affected title, abstract, or discussion against the same supplied result used in the outline. For example, a lower median deficit across tested futures supports a claim about that metric. A claim about improved reliability requires evidence about reliability.
- For the affected manuscript sections, check the chosen structure and rhetorical purpose; whole papers use IMRaD or a fitting variant unless the venue specifies otherwise.
- Check that prose and structure suit the assignment and venue, each paragraph holds one point, and topic and stress positions carry the intended emphasis. Check whole-paper architecture only when it was in scope.
- When two or more sections are in scope, check them against each other: the introduction raises no problem the paper leaves unaddressed; the results report every analysis the methods describe; each discussion paragraph interprets a finding of this paper and introduces no new result; the conclusion answers the objective stated at the end of the introduction ([@silveira-2022](references/bibliography.md#^silveira-2022)).
- For a whole paper, read only the title, abstract, headings, figure titles, and conclusion. They must give the contribution claim and its main support, because most reviewers and readers make only that pass ([@keshav-2007](references/bibliography.md#^keshav-2007)); revise the abstract or subheadings when they do not.

## Output

Return the requested prose, outline, or argument design. Keep craft decisions internal unless the user requests rationale or they materially change the claim or structure. Report unsupported claims or unresolved constraints briefly; do not append a mandatory architecture or handoff report to finished prose.

## References

- Fixing the argument or the macro-structure: `references/architecture-and-argument.md`
- Outlining or drafting a specific section or a review article: `references/section-playbook.md`
- Converting an outline to prose, or tightening sentences: `references/prose-craft.md`
- Resolving a `[@key]` to a full APA reference and portable URL: `references/bibliography.md`
