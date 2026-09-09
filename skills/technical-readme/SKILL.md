---
name: technical-readme
description: >
  Use when authoring or auditing README.md for a tool, package, project root,
  subdirectory, or configuration area. Trigger on section selection or order,
  install-versus-usage placement, badges, screenshots, contribution guidance,
  or a README that became a feature dump. For first-encounter orientation, not
  guided learning (`tutorial-authoring`) or durable rationale (`design-document`).
theme: writing
version: v0.4.0
---

# Technical README

## Scope

The README artifact contract: what a README owes its reader, which sections it
includes, how it orders them, and when elements such as badges, a table of
contents, screenshots, license details, or contribution guidance earn space.

The skill covers tool/package, project-root, subdirectory, and configuration-area
READMEs. It owns structure and reader decisions, not sentence-level prose.

## Artifact Router

- **First-encounter orientation** — use this skill; readers scan to decide what
  something is, whether it applies, and what to do next.
- **Guided learning** — use `tutorial-authoring`; readers complete a sequential
  worked example and interpret its results.
- **Durable rationale** — use `design-document`; readers recover alternatives,
  consequences, validation, and decision history.
- **Current project lookup** — use `project-reference-docs`; readers need the
  maintained architecture, convention, or operational answer rather than
  first-encounter orientation.

## Non-Goals

- Use `writing-feedback-revision` for voice, tone, and sentence-level revision
  after the README structure is settled.
- Use `project-instructions` for AGENTS.md, CLAUDE.md, and other instructions
  written for agents rather than human readers.
- Use `project-reference-docs` for maintainer guides, convention references,
  current architecture descriptions, and operational references.
- Use `markdown-mermaid-writing` for Markdown syntax, diagrams, callouts, and
  link mechanics; use `frontend-design` when visual presentation is itself the
  deliverable.
- Route API reference to `api-documenter`, academic prose to the relevant
  scientific-writing capability, and runbooks or incident procedures to their
  repository conventions.
- Treat writing roles as artifact owners; this skill supplies reusable README
  craft rather than an author persona.

## Operating Rules

1. **Classify the README before drafting.** Choose tool/package, project-root,
   subdirectory, or configuration-area. Load
   `references/readme-type-matrix.md` for the default and conditional sections.
2. **Name the reader and immediate decision.** A README supports rapid
   evaluation and orientation. If the reader instead needs a complete learning
   arc or design rationale, route to the adjacent artifact skill.
3. **Open with what, who for, and why it matters.** Put this lede before install
   commands, feature inventories, and implementation details.
4. **Select sections by reader need.** What and How are the floor; add Why,
   status, ownership, contribution, license, or operational context only when
   they affect the reader’s next decision. Developer process notes and change
   history never qualify — the commit log, a changelog, or the DEVLOG owns
   them (audit pattern *audience bleed*).
5. **Order by commitment.** Put broad, fast-to-evaluate information first and
   narrow detail later. Load `references/section-order.md` for type-specific
   Install-versus-Usage and license-placement decisions.
6. **Make every optional element earn its place.** Load the type matrix for
   TOC, badge, screenshot, contribution, tracked-versus-ignored, and
   fresh-machine defaults. Include an element only when it answers an imminent
   reader question.
7. **Keep the README bounded and factual.** Replace unsupported superlatives
   with verifiable claims and link to tutorials, API reference, design records,
   or `project-reference-docs` instead of inlining them.
8. **Treat examples and operational claims as release surface.** Recheck the
   README when commands, dependencies, paths, status, or links change.

## Workflow

1. Identify the README type with `references/readme-type-matrix.md`.
2. Write one sentence naming the reader and the decision they are making.
3. Select the default and conditional sections for that type.
4. Order them with `references/section-order.md`, resolving Install versus
   Usage and license placement explicitly.
5. Record include/omit calls for optional elements using the type matrix.
6. Load `references/template-skeletons.md` when a starting scaffold will help;
   specialize it rather than treating it as finished text.
7. Draft enough orientation and usage material for the next decision, then
   link to deeper artifact types.
8. Run `references/audit-checklist.md` and fix every applicable finding at its
   source.
9. Hand sentence-level refinement to `writing-feedback-revision` after the
   structure is stable.

## Verification

Confirm the README type, reader decision, lede, section set, and ordering.
Verify every optional element against the type matrix, walk the audit checklist,
and test or otherwise validate commands, code examples, and links.

Success means every applicable checklist item passes. Report untested examples,
unverified links, intentional deviations from the type defaults, and residual
risk. Hand meaningful changes to this skill itself to `skill-maintenance` for a
verification review.

## Output

- State the README type and reader-decision sentence.
- Report the ordered section list and the include/omit decisions for optional
  elements.
- For an audit, list the structural findings and fixes.
- Explain non-obvious deviations and identify the reference that governed each
  decision.
- Separate structural work from any sentence-level prose handoff.

## References

- `references/readme-type-matrix.md` — per-type section and optional-element
  defaults; load when classifying or selecting contents.
- `references/section-order.md` — reader-funnel ordering plus Install/Usage and
  license-placement decisions; load when ordering sections.
- `references/template-skeletons.md` — type-specific starting scaffolds; load
  when drafting a new README.
- `references/audit-checklist.md` — structural and maintenance anti-patterns;
  load for every audit or pre-publication review.
- `references/bibliography.md` — bundled metadata for evidence used in the
  supporting references.
- `writing-feedback-revision` — sentence-level prose revision after structure.
- `technical-writer` (role) — typical artifact owner for README work.
- `project-reference-docs` — maintained-current project lookup material beyond
  README orientation.
