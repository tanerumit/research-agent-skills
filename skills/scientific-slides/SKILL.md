---
name: scientific-slides
description: >
  Use when planning, building, or reviewing a talk that presents research or
  technical evidence: a conference talk, seminar, stakeholder or decision
  briefing, project progress meeting, or workshop session. Trigger when
  turning a paper, report, or analysis into slides, adapting figures for
  projection, fitting a talk to a time slot, or checking a deck for evidence,
  citations, and legibility. Not for chart or map production
  (data-visualization) or PPTX and Quarto mechanics
  alone (pptx, quarto).
theme: writing
version: v0.1.3
---

# Scientific slides

## Scope

Plan a talk as a spoken argument that slides support: what the audience should leave with, which evidence earns a slide, in what order, and in how much time. The skill is independent of the file format. `pptx` builds and checks PowerPoint files; `quarto` builds and checks RevealJS decks.

## Non-Goals

- Designing a chart or map: `data-visualization`, or the `dataviz-designer` role. This skill covers choosing and adapting a finished figure for a slide.
- Explanatory diagrams: `diagram-design`.
- File mechanics, themes, rendering, and export: `pptx` or `quarto`.
- The manuscript, report, or brief the talk is drawn from: its own writing skill.

## Rules

1. **Never invent evidence.** No made-up results, citations, uncertainty statements, or figures. Placeholder content is labelled as a placeholder until it is replaced.
2. **Claim, audience, and time come first.** Fix them before choosing a template or a format.
3. **One job per slide, stated in its title.** The title is the conclusion the audience should draw, so that the titles read in order give the argument.
4. **Simplifying a figure must not change what it says.** Units, uncertainty, denominators, scenarios, and caveats survive the adaptation.
5. **Cite beside the claim.** A short citation sits next to the claim or figure it supports. A closing reference slide alone does not do this.
6. **An estimate is not a rehearsal.** Give speaking times as estimates with their assumptions. Report a timed run only when the speaker did one.
7. **A deck file is checked as rendered.** Source that looks right does not show overflow, overlap, or unreadable labels.

## Procedure

For a new deck or a restructuring, follow every step. For a bounded revision or a review, keep the existing plan, format, and design, and do only the affected steps.

1. **Frame the talk.** Record the talk type, duration and whether questions are inside it, the audience and what they already know, the venue and delivery mode, and the required format.
2. **Write the deck plan.** One thesis, one to three takeaways, a time budget by section, and a slide inventory. Load `references/deck-plan.md`.
3. **Choose the format** from the table below, unless the user or venue has fixed it.
4. **Select and adapt the evidence.** Reuse the project's existing figures before making new ones. Load `references/figures-and-evidence.md`.
5. **Set visual direction and build.** When choosing or revising canvas, layouts, or alignment, load `references/visual-layout.md`. When choosing or revising deck colours or type, load `references/slide-palettes.md` or `references/typography.md` at the relevant decision. Pass the affected choices to the format skill. For a plan-only request, return each slide's title, content, figure, and speaker note, plus visual directions where requested.
6. **Review.** Load `references/review.md`. Check a plan for argument and evidence; check a file as rendered.

| Situation | Format | Skill |
|---|---|---|
| Collaborators edit the slides, the venue requires `.pptx`, or an institutional template applies | PowerPoint | `pptx` |
| The deck should rebuild from code, with computed figures and managed citations | Quarto RevealJS | `quarto` |

Keep the editable source beside any PDF made for delivery. Do not convert a whole deck between formats; fonts, equations, and builds are lost.

## Output

Return the slide plan, the revised content, or the deck. For a file, state the result of the rendered check. Give timing as an estimate or a measured run, and say which. Name what was not checked: the venue's screen, fonts on the presenting machine, and accessibility.

## References

- `references/deck-plan.md` — the plan template, narrative arc, talk types, slide inventory, time budget, and backup slides.
- `references/figures-and-evidence.md` — selecting evidence, adapting figures for projection, tables and equations, citations and provenance.
- `references/review.md` — the three review passes, projection-specific design checks, and issue severity.
- Choose or revise the canvas, layouts, or alignment with [Visual layout](references/visual-layout.md).
- Set or revise the deck's colour system with [Slide palettes](references/slide-palettes.md).
- Choose or revise heading and body fonts, sizes, and spacing with [Typography](references/typography.md).
- `NOTICE.md` and `LICENSE` — upstream attribution and licence for the adapted guidance.
