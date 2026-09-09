---
name: tutorial-authoring
description: >
  Use when writing or revising tutorials, walkthroughs, vignettes, teaching
  notebooks, or workshop materials. Trigger on a missing learning arc,
  unexplained code or output, feature-dump structure, or reader-hostile
  sequencing. For guided learning, not first-encounter orientation
  (`technical-readme`) or durable rationale (`design-document`).
theme: writing
version: v0.3.1
---

# Tutorial Authoring

## Scope

Format-agnostic tutorial craft: audience framing, learning objectives,
narrative arc, workflow overview, runnable examples, prose around code, output
interpretation, summary, and common teaching-document anti-patterns.

The audience is an end user learning to use a package, library, method, or
technique to get a result. Assume baseline literacy in the surrounding
ecosystem but no familiarity with the specific tool or domain.

## Artifact Router

- **First-encounter orientation** — use `technical-readme`; readers scan to
  decide what something is and what to do next.
- **Guided learning** — use this skill; readers complete a sequential worked
  example and interpret its results.
- **Durable rationale** — use `design-document`; readers recover alternatives,
  consequences, validation, and decision history.
- **Current project lookup** — use `project-reference-docs`; readers consult a
  maintained answer rather than follow a teaching sequence.

Pair this craft skill with a format skill such as `quarto` and, when
needed, an artifact-scope skill such as `r-vignettes`.

## Non-Goals

- Use reference-documentation roles or skills for function-by-function API
  reference.
- Use `project-reference-docs` for maintainer, convention, architecture, and
  operational lookup documents that do not teach a sequential workflow.
- Use `quarto` for Quarto syntax, chunk labels,
  callouts, and project policy.
- Use `r-vignettes` for R-package vignette paths, render commands, and `.qmd`
  defaults.
- Treat writing roles as artifact owners; this skill supplies reusable
  tutorial craft rather than an author persona.

## Operating Rules

1. **Name the audience and outcome before drafting.** State what the reader
   will accomplish, why it matters, and any assumed baseline knowledge.
2. **Show the workflow before its steps.** Give readers a compact roadmap and
   preview the output before the first substantive code block.
3. **Build one sequential learning arc.** Each section advances the same worked
   example and makes the transition to the next step explicit.
4. **Put purpose before code.** Precede every code block with the reason for the
   step and keep the code minimal and runnable.
5. **Interpret every material output.** State what the reader should observe,
   what it means, and which decision or next step follows.
6. **Expose user decisions, not implementation internals.** Show parameters the
   reader must choose; link to reference documentation for exhaustive options.
7. **Keep domain guidance practical and defensible.** Define unavoidable terms
   on first use and express assumptions as consequences for use.
8. **Close the learning loop.** Recap what the reader can now do and point to
   the next tutorial or reference material.

## Workflow

1. Name the audience, learning objective, prerequisites, and expected output.
2. Outline a single narrative arc from overview through worked steps to
   interpretation and summary.
3. Load `references/checklist.md` for the detailed structure scaffold and
   anti-pattern catalogue.
4. Draft minimal runnable examples with explanatory prose and interpreted
   outputs.
5. Pair with format- and artifact-specific skills when the deliverable requires
   them.
6. Run the checklist and execute the tutorial from a clean session when
   feasible.

## Tone and Voice

- Address the reader directly with concise, warm, practical language.
- Prefer qualified guidance such as “This works well for most cases” over
  unsupported absolutes.
- Remove filler and implementation history that do not help the reader act or
  understand.

## Verification

Run `references/checklist.md` before publishing. Confirm that the tutorial has
a stated audience and outcome, an overview before code, a coherent sequence,
runnable examples, interpreted outputs, and a useful closing pointer.

Report skipped checklist items, unrun code, unverified outputs, and residual
risk. Hand meaningful changes to this skill itself to `skill-maintenance` for a
verification review.

## Output

- State the audience, learning objective, tutorial structure, code verification
  status, checklist result, and remaining risk.
- Separate tutorial-craft issues from format, package-vignette, and API-reference
  concerns.

## References

- `references/checklist.md` — detailed structure scaffold, anti-pattern fixes,
  and publishing checklist; load when outlining or reviewing a tutorial.
- `r-vignettes` — R-package vignette scope, render commands, and `.qmd`
  conventions.
- `quarto` — Quarto formatting, feature syntax, and policy defaults.
- `quarto` — Quarto repository policy and authoring conventions.
- `api-documenter` (role) — reference documentation rather than guided learning.
- `project-reference-docs` — maintained-current project lookup rather than a
  guided learning arc.
