---
name: scientific-writing
description: >
  Use when architecting or drafting a research manuscript — the argument spine,
  single contribution claim, IMRaD or a fitting variant, and any section
  written as full-paragraph scientific prose. Trigger when contribution claim,
  IMRaD, CARS, C-C-C, funnel/hourglass, red thread, or
  full-paragraph-not-bullets appear. Invoke for climate-water manuscripts on a
  Word+Zotero toolchain. Not for citation mechanics, evidence search/PRISMA,
  revising an existing draft, the .docx file, or peer review — use
  citation-management, literature-review, writing-feedback-revision, docx, or
  academic-reviewer.
theme: writing
version: v0.1.1
---

# Scientific Writing

## Scope

Authoring rules for the manuscript layer of a research paper: design the argument spine and single contribution claim, structure the paper in IMRaD or a named variant, write each section (abstract, introduction, methods, results, discussion) as full-paragraph scientific prose, and enforce topic-sentence and paragraph-flow discipline down to the sentence. The craft core is general; worked examples and voice tilt to climate-water research (hydrology, climate risk, adaptation, decision-making under uncertainty) on a Word plus Zotero toolchain. This skill owns what the paper argues, how it is structured, and how it reads — it stops at every neighboring artifact: the bibliography, the evidence base, the Word file, the figures, and the review of what was written.

This skill is reference material consulted by the `academic-writer` role (which binds it `always`) and by the user drafting directly; it is not owned by one role. See `role-design` for the role/skill split. The backing article is `wiki/!meta/scientific-writing.md` (promotion pending).

## Non-Goals

- Use `citation-management` for citation mechanics — DOI-to-BibTeX/CSL, bibliography formatting, cited-vs-defined audits, Zotero reference round-trip. This skill integrates citations into prose but does not produce or validate bibliography entries.
- Use `literature-review` for systematic search, screening, appraisal, and PRISMA/ROSES accounting. This skill drafts the paper; PRISMA appears here only as a thin optional pointer for review papers, and the machinery stays with `literature-review`.
- Use `writing-feedback-revision` to critique or revise an existing draft. This skill authors and structures new prose; that skill reviews a draft already written.
- Use `docx` for the Word file itself — headings, TOC, page numbers, tracked changes, find/replace, styling. This skill owns prose and structure; the handoff is at "put the drafted prose into the .docx."
- Use `data-visualization` for figure design craft, and `ggplot2` or `python-plotting` for the plotting code. This skill decides when a figure or table carries the argument and how prose references it; it produces no AI-generated schematics and mandates no graphical-abstract step.
- Treat peer-review judgment, journal fit and cover letters, response-to-reviewers letters, and Quarto/LaTeX venue templates as out of scope; route them to the `academic-reviewer` role, the planned journal-submission skill, the `academic-writer` role, and the Word+Zotero toolchain respectively.

## Operating Rules

- Set a single contribution claim before drafting — one sentence the whole paper argues, ideally surfaced in the title; if a reader cannot summarize the paper in one sentence, the claim is not yet singular ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Use IMRaD as the default macro-structure and name the variant (review, methods/tool, modeling) when the content demands it, rather than inventing a bespoke order; the value of the standard structure is that readers find each type of information in its expected place ([@sollaci-2004](references/bibliography.md#^sollaci-2004)).
- Apply the context–content–conclusion (C-C-C) reveal order at every scale — paper, section, and paragraph — opening with context, delivering the new content, and closing on the conclusion to be remembered ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Build the argument as claims–reasons–evidence: every claim carries reasons a reader should accept it, every reason carries evidence, and plausible counter-claims are answered rather than ignored ([@booth-2016](references/bibliography.md#^booth-2016)).
- Open the introduction with the CARS moves — establish the territory, establish the niche (the gap), occupy the niche — and keep the territory move to the prior work that makes the gap visible, not a broad literature review ([@swales-1990](references/bibliography.md#^swales-1990); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Build the paper's shape as an hourglass: funnel the introduction from broad context down to the specific gap, and mirror it in the discussion, widening from the findings back out to significance ([@kotz-2013](references/bibliography.md#^kotz-2013); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Write every section as full paragraphs of flowing prose, never bullet points — a paragraph carries the logical connective tissue that a bullet list drops.
- Write in two stages: outline each section as key points in C-C-C order first, then convert the outline to prose; do not draft finished sentences straight from data. Load `references/prose-craft.md` for the outline-to-prose recipe.
- Set old, orienting information in each sentence's topic position and new, emphasis-worthy information in its stress position; keep grammatical subjects close to their verbs and express each clause's action in its verb ([@gopen-1990](references/bibliography.md#^gopen-1990)).
- Make characters the grammatical subjects and their actions the verbs; convert nominalizations back into verbs to restore agency and lift the reader's reconstruction burden ([@williams-style](references/bibliography.md#^williams-style); [@gopen-1990](references/bibliography.md#^gopen-1990)).
- Follow old-to-new flow (cohesion) and a consistent topic string (coherence) across a paragraph, and hold one point per paragraph, announced or resolved in a topic or concluding sentence ([@williams-style](references/bibliography.md#^williams-style); [@mensh-2017](references/bibliography.md#^mensh-2017)).
- Apply authorial effort in proportion to readership: concentrate on title, abstract, figures, and the outline that fixes the argument's logic, since the methods section is read least ([@mensh-2017](references/bibliography.md#^mensh-2017)).
- Treat C-C-C and OCAR narrative framing as a tuning choice, not a right-versus-wrong: default to C-C-C for a specialist archival paper (the patient reader), and use OCAR narrative tension where engagement is the binding constraint (the impatient reader); name the choice rather than mixing the two incoherently. Load `references/architecture-and-argument.md` for the trade-off ([@mensh-2017](references/bibliography.md#^mensh-2017); [@schimel-2012](references/bibliography.md#^schimel-2012)).
- Cite each load-bearing craft claim through `references/bibliography.md`; resolve every `[@key]` there rather than against a repository-local archive.

## Workflow

1. Fix the argument. State the single contribution claim in one sentence, then the claims–reasons–evidence spine that supports it. Load `references/architecture-and-argument.md`.
2. Choose the container. Adopt IMRaD or name the variant the content demands, and set the hourglass shape (funnel introduction, mirrored discussion).
3. Outline each section. Write key points in C-C-C order per section; open the introduction on the CARS moves. Load `references/section-playbook.md` for per-section conventions.
4. Convert to prose. Turn each outline into full paragraphs — one point per paragraph, topic and stress positions used, old-to-new flow held. Load `references/prose-craft.md`.
5. Weight effort and choose framing. Concentrate on the high-traffic elements; decide C-C-C versus OCAR framing for the reader and venue, and record the choice.
6. Verify and hand off. Run the structural checks below; hand the bibliography to `citation-management`, the file to `docx`, and the finished draft to `writing-feedback-revision` or `academic-reviewer`.

## Verification

- Check that the paper states one contribution claim summarizable in a single sentence, and that each section advances it.
- Verify that the structure is IMRaD or a named variant, that the introduction runs territory-to-niche-to-occupancy, and that the discussion mirrors the introduction's funnel.
- Check that every section is full-paragraph prose with no bullet lists, that each paragraph holds one point, and that topic and stress positions carry the intended emphasis.
- Verify that each load-bearing craft claim resolves to a `[@key]` block id in `references/bibliography.md`.
- Hand off scoring, benchmarking, and quality review to `skill-maintenance`; hand off manifest and activation wiring to `brain-agent-system`.

## Output

- Report the argument spine: the single contribution claim, the chosen IMRaD variant, and the framing decision (C-C-C or OCAR) with its reason.
- Name each drafted section and the C-C-C or CARS pattern it follows.
- List the handoffs made — bibliography to `citation-management`, file to `docx`, review to `writing-feedback-revision` or `academic-reviewer` — and any residual risk, such as a claim that still reads as two contributions.

## References

- `references/architecture-and-argument.md` — load when fixing the argument or the macro-structure; IMRaD and its variants, the single-contribution rule, C-C-C at every scale, claims–reasons–evidence, OCAR, and the C-C-C-versus-narrative tension.
- `references/section-playbook.md` — load when outlining or drafting a specific section; the CARS introduction moves, the funnel/hourglass shape, and abstract/methods/results/discussion conventions with the effort budget.
- `references/prose-craft.md` — load when converting an outline to prose or tightening sentences; reader-expectation craft, topic/stress positions, cohesion and coherence, nominalization repair, the two-stage method, and a worked climate-water rewrite.
- `references/bibliography.md` — load when resolving a `[@key]` to a full APA reference and portable URL.
