---
name: scientific-slides
description: >
  Use when building a scientific conference talk, academic seminar, or research
  briefing. Trigger when preparing thesis-defense slides, grant-pitch decks, or
  journal-club presentations. Invoke when adapting scientific figures for
  projection or reviewing research slides for timing, citations, accessibility,
  and visual integrity. Not for corporate decks, chart production, or
  PPTX/Quarto mechanics alone.
theme: writing
version: v0.1.1
---

# Scientific slides

## Scope

Design research talks as spoken arguments supported by slides. This skill owns
scientific deck architecture, slide-level communication choices, evidence
placement, timing, and presentation-specific review. It is format-independent:
use the appropriate format skill to create or edit the actual deck.

**Role/skill boundary:** the `presentation-designer` role applies this reusable
expertise to a bounded deck deliverable. This skill remains role-independent so
researchers, writers, and implementation agents can consult the same
scientific-presentation rules.

## Non-Goals

- Exclude corporate, sales, or marketing decks without scientific
  evidence or research-talk constraints.
- Use the relevant data-visualization or image-generation capability for
  producing analytical charts or scientific illustrations; this skill only
  governs their presentation context.
- Use `pptx`, `quarto`, or `revealjs` for implementing
  `.pptx`, Quarto/RevealJS, or other file-format mechanics.
- Use the relevant writing role for a paper, report, or policy brief whose
  primary deliverable is prose.
- Never invent citations, results, uncertainty statements, or visual evidence.

## Adjacent Capabilities

- Use the `presentation-designer` role for a build-ready deck plan or completed
  presentation with this skill loaded.
- Use `dataviz-designer` for analytical chart or map design; this skill governs
  how verified figures are selected and adapted for slides.
- Use `pptx` for `.pptx` implementation; use `quarto` or
  `revealjs` for Quarto/RevealJS implementation.
- Use the corresponding writing role for manuscript, documentation, or
  policy-brief prose rather than converting the document workflow into slides.

## Operating Rules

- Start with the talk's claim, audience, and time budget before choosing a
  template or authoring format.
- Set one communicative job and one sentence-level takeaway for each slide.
- Build the spoken narrative and visual evidence together. Slides support the
  speaker; they are not a compressed manuscript or teleprompter.
- Prefer evidence-bearing visuals over decoration. Preserve units, uncertainty,
  denominators, provenance, and caveats when simplifying figures.
- Use consistent hierarchy, layout logic, typography, and colour semantics
  across the deck. Vary composition only when the content calls for it.
- Cite sources legibly and adjacent to the claim or visual they support.
- Ensure the design works for projection, accessibility, and the actual
  delivery environment.
- Render and inspect the final artifact; source correctness does not prove
  visual correctness.

## Workflow

1. **Frame the talk.** Record talk type, duration, Q&A allocation, audience,
   venue, delivery mode, required format, and the decision or understanding the
   audience should leave with.
2. **Write the deck contract.** State one thesis, one to three takeaways, a
   section-level time budget, and a slide inventory with each slide's job,
   message, evidence, and speaking time. Load
   `references/deck-architecture.md`.
3. **Choose the authoring route.** Select PowerPoint, Quarto/RevealJS, Beamer,
   or another user-required format based on editability, reproducibility,
   mathematics, collaboration, and venue constraints. Load
   `references/format-routing.md`.
4. **Build the evidence spine.** Select only the results, methods, comparisons,
   and citations needed to support the takeaways. Adapt figures using
   `references/scientific-figures.md`.
5. **Set the design system.** Define typography, palette, spacing, recurring
   layouts, citation treatment, and accessibility constraints before styling
   individual slides. Load `references/slide-design.md`.
6. **Produce the deck.** Use the selected format skill and reuse existing
   project figures before generating new visual material.
7. **Review the rendered artifact.** Inspect the montage for flow, then each
   slide for overflow, overlap, hierarchy, legibility, consistency, and
   scientific accuracy. Load `references/visual-review.md`.
8. **Rehearse and cut.** Time the spoken talk, establish checkpoints and a skip
   plan, revise transitions, and protect the conclusion. Load
   `references/delivery-and-timing.md`.

## Verification

- Verify that the deck contract identifies the audience, thesis, takeaways,
  time budget, and one job per slide.
- Verify that every claim-bearing slide has adequate evidence or a citation and
  every adapted figure preserves scientific meaning and uncertainty.
- Check the rendered deck for clipped or overlapping content, unreadable
  labels, accidental inconsistencies, and unsupported decorative visuals.
- Verify that rehearsal fits the allocated time with a deliberate buffer and a
  viable cut path.
- Open the delivered source and exported fallback in the target environment.
- Use `skill-maintenance` for verification review after meaningful trigger,
  boundary, or behavior changes; use `brain-agent-system` for activation and
  vendoring changes.

## Output

Provide the deck contract, slide inventory or completed deck, format choice,
rendered-review findings, rehearsal result, and any remaining content,
accessibility, or venue risk.

## References

- `references/deck-architecture.md` — load for narrative arc, talk-type
  adaptation, slide inventory, and section planning.
- `references/slide-design.md` — load for typography, palette, layout,
  accessibility, and design-system decisions.
- `references/scientific-figures.md` — load when selecting, simplifying, or
  presenting data, equations, tables, methods, or citations.
- `references/format-routing.md` — load when choosing PowerPoint,
  Quarto/RevealJS, Beamer, PDF, or a mixed workflow.
- `references/visual-review.md` — load for render-inspect-revise procedure,
  issue severity, and acceptance checks.
- `references/delivery-and-timing.md` — load for pacing, rehearsal,
  transitions, Q&A, and contingency planning.
- `NOTICE.md` and `LICENSE` — upstream provenance and MIT license for adapted
  guidance and retained Beamer templates.
- `assets/beamer-template-conference.tex` — starting point for a short
  conference talk.
- `assets/beamer-template-seminar.tex` — starting point for an academic
  seminar.
- `assets/beamer-template-defense.tex` — starting point for a thesis defense.
