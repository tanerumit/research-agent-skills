---
name: project-reference-docs
description: >
  Use when creating a maintainer guide or convention reference. Trigger when
  refactoring a current architecture or operational reference that is bloated,
  stale, or mixes current and historical content. Invoke when splitting an
  oversized reference, mapping canonical sources, or removing obsolete
  archaeology. Not for README orientation (`technical-readme`), design
  rationale (`design-document`), agent instructions (`project-instructions`),
  or API reference (`api-documenter`).
theme: writing
version: v0.1.0
---

# Project Reference Docs

## Scope

Craft living project documents that readers consult for the current answer:
maintainer guides, convention references, current architecture descriptions,
and operational references.

This skill owns content boundaries, lifecycle classification, canonical-source
mapping, replace-not-append maintenance, history separation, split safety, and
staleness audits. It does not decide repository placement, Markdown mechanics,
or the structure of adjacent document genres.

Writing roles own the document deliverable; this skill supplies reusable
current-reference craft to any role or root agent that needs it.

## Non-Goals

- Use `project-system` to decide where durable, temporary, and historical
  artifacts belong.
- Use `project-instructions` for AGENTS.md, CLAUDE.md, and other
  behavior-changing agent instructions.
- Use `technical-readme` for README orientation and first-encounter decisions.
- Use `tutorial-authoring` for sequential guided learning.
- Use `design-document` for rationale, alternatives, consequences, design
  history, and architecture decision records.
- Use `api-documenter` for function, class, package, schema, service, or API
  reference.
- Use `task-brief` for bounded implementation assignments.
- Use `markdown-mermaid-writing` for Markdown syntax, diagrams, cross-reference
  mechanics, and presentation conventions.

## Operating Rules

1. **Classify the artifact and lifecycle before editing.** Load
   `references/artifact-router.md` for every task. Assign exactly one primary
   lifecycle policy: `maintained-current`, `append-only`,
   `frozen-with-supersession`, or `temporary`.
2. **Name one primary reader question per load unit.** Split material when a
   reader must load unrelated sections to answer an independent question.
3. **Set an explicit load budget.** Record the measurement, limit, and evidence
   used to choose it. Prefer an actual token budget for agent-consumed
   documents; otherwise use words, lines, or bytes. Review structure before
   the document exceeds the limit.
4. **Map claims to canonical sources.** Identify whether each volatile claim is
   governed by code, tests, schemas, configuration, generated output, or a
   prose-only authority. Keep the reference canonical only for semantics that
   have no stronger source.
5. **Replace superseded content instead of appending updates.** Integrate the
   new current state into the owning section, then remove or relocate the old
   account. Do not accumulate dated amendments, review-round notes, or parallel
   descriptions of successive implementations.
6. **Route history and archaeology explicitly.** Load
   `references/history-and-archaeology.md` whenever a document contains
   incidents, rejected alternatives, obsolete architecture, review discussion,
   dated migration narrative, or other evidence about the past.
7. **Keep description separate from rationale.** A current architecture or
   operational reference may state what components, interfaces, conventions,
   and recurring procedures exist now. Route why they were chosen and which
   alternatives lost to `design-document`.
8. **Split without breaking navigation.** Inventory inbound links and heading
   anchors, preserve stable anchors where the format permits, update known
   links, and publish an old-to-new heading map when content moves.
9. **Verify staleness in both directions.** Check that every documented source
   still supports the prose and that relevant source structure has not grown or
   changed in ways the document omits. Load `references/audit-checklist.md` for
   every audit and before completing a material refactor.
10. **Report uncertainty rather than filling gaps with archaeology.** Mark an
    unverified current claim, identify the missing authority, and keep recovered
    historical evidence separate from the maintained reference.

## Workflow

1. Load `references/artifact-router.md`; identify the reader question, document
   genre, lifecycle policy, and any adjacent-skill handoff.
2. If repository placement is unsettled, use `project-system` before creating or
   moving an artifact.
3. For an in-scope `maintained-current` document, load
   `references/current-state-reference.md`.
4. State the primary reader question and load-unit boundary.
5. Set the size or token budget and record how it will be measured.
6. Build the canonical-source map before drafting volatile detail.
7. Draft or revise the current answer in place. Replace superseded passages
   rather than adding an update section.
8. Load `references/history-and-archaeology.md` when historical material appears;
   retain only past facts that change the reader's next action, phrased as
   current constraints with an evidence pointer.
9. When splitting, inventory anchors and inbound links, create the old-to-new
   map, and update known consumers.
10. Run `references/audit-checklist.md`; resolve or report every applicable
    finding.

## Verification

- Confirm the artifact has one primary lifecycle policy and one primary reader
  question per load unit.
- Confirm its load budget, measurement method, and current measured size are
  reported.
- Confirm every volatile claim has a canonical source or an explicit
  verification gap.
- Confirm superseded prose was replaced or routed, not accumulated.
- Confirm historical evidence has an explicit destination governed by the
  target repository rather than an invented archive location.
- Confirm split documents preserve or map anchors and that known inbound links
  resolve.
- Confirm both forward and reverse staleness checks were performed through
  resolved targets.
- Confirm reciprocal handoffs with every adjacent owned skill present in the
  portfolio; report a missing return pointer as a wiring defect. A missing
  return pointer from a vendored skill is expected.
- Hand manifest, theme, activation, and role-binding work to
  `brain-agent-system` in repositories that provide it.
- Hand scoring, remediation review, and trigger/eval benchmarks to
  `skill-maintenance`.

## Output

- State the artifact genre, lifecycle policy, reader question, and load-unit
  boundary.
- Report the load budget, measurement method, and measured size.
- Summarize the canonical-source map and unresolved verification gaps.
- List content replaced, retained, relocated, or frozen.
- For a split, provide the old-to-new heading map and link-check result.
- For an audit, report forward and reverse staleness evidence plus residual
  risks.

## References

- `references/artifact-router.md` — load for every task to select the artifact
  owner and lifecycle policy.
- `references/current-state-reference.md` — load before authoring or
  substantially refactoring an in-scope maintained-current document.
- `references/history-and-archaeology.md` — load when current prose contains or
  may inherit historical evidence, obsolete implementation detail, or revision
  narrative.
- `references/audit-checklist.md` — load for every audit and before completing a
  material refactor or document split.
