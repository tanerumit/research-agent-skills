---
name: design-document
description: >
  Use when a substantial methodological, scientific, technical,
  architectural, agent-workflow, or capability-pipeline change needs a
  durable design document. Trigger when the user says design doc, design
  document, method spec, workflow spec, capability spec, decision record, ADR,
  architecture decision, alternatives, consequences, or validation plan. For
  durable rationale, not first-encounter orientation (`technical-readme`) or
  guided learning (`tutorial-authoring`).
theme: writing
version: v0.12.1
---

# Design Document

## Scope

Durable method specs, workflow specs, and decision records for substantial changes where context, alternatives, assumptions, consequences, validation, and revision history must remain visible after implementation.

Loaded per author spawn by `design-review-loop`, whose author role drafts and revises the design under review against this contract.

## Artifact Router

- **First-encounter orientation** — use `technical-readme`; readers scan to
  decide what something is and what to do next.
- **Guided learning** — use `tutorial-authoring`; readers complete a sequential
  worked example and interpret its results.
- **Durable rationale** — use this skill; readers recover context, alternatives,
  consequences, validation, and revision history after implementation.

**When the subject is a software system rather than an agent process, take the
structure from the target repository and the contract from this skill.** The
three genres below are a method, an *agentic* workflow, and a decision — so a
design for a pipeline, service, schema, or module boundary matches none of them
cleanly, and `references/workflow-spec.md`'s required headings (`Owner role` per
stage, `Roles, skills, and responsibilities`) have no honest content to carry. In
that case follow the repo's own design-doc house style — most codebases that
write these already have one, visible as a `<topic>-design.md` or `design-vN.md`
precedent — and take from the matching reference only the parts that are genre-
independent: the metadata block with `Status`/`Date`/`Revisions`, at least one
seriously-argued alternative with the conditions that would make it preferable,
falsifiable consequences, and a validation plan. Choose the decision record
instead when the durable output is the *choice* rather than the specification.

## Non-Goals

- Use `task-brief` for bounded implementation assignments.
- Use `project-reference-docs` for maintained-current architecture,
  implementation, convention, or operational references whose primary purpose
  is to state what is true now rather than preserve design rationale.
- Use the target repository's retrospective template or conventions for
  after-action review.
- Use `design-audit` for user-led interactive review of existing code or workflows.
- Use `role-design` or `skill-design` for agent artifact authoring.
- Treat the role/skill boundary as document protocol versus author persona: this skill supplies the design-document contract.

## When To Use

Use this skill when a change is big enough that the *why*, the *alternatives*, and the *consequences* need to outlive the commit that introduces it. Three genres are in scope:

- **Method spec** — a scientific or computational method: new model, new estimator, new data-processing pipeline, new calibration/validation regime. Captures equations, assumptions, data provenance, parameters, validation plan, uncertainty treatment.
- **Workflow spec** — a repeatable operational or agentic workflow: multi-agent pipeline, handoff chain, capability lifecycle, review loop, or artifact contract. Captures stages, actors, inputs, outputs, gates, validation, and portfolio fit.
- **Decision record** (ADR — Architecture Decision Record) — a non-trivial architectural, scientific, or tooling choice: component boundaries, dependency adoption, schema migration, replacement of an existing subsystem. Captures context, decision, consequences, alternatives considered.

Multiple genres may apply to the same change (e.g., a new risk model needs a method spec and a decision record about how it plugs into the pipeline). In that case, write each relevant document and cross-link them.

## Router

- **"design doc" / "design document"** → infer genre from context; if ambiguous, ask once: method spec, workflow spec, decision record, or a combination. Then follow the matching reference(s).
- **"method spec"** → read `references/method-spec.md` and produce the spec.
- **"workflow spec" / "capability spec" / "agent workflow" / "multi-agent workflow"** → read `references/workflow-spec.md` and produce the spec.
- **"decision record" / "adr" / "architecture decision"** → read `references/decision-record.md` and produce the decision record.
- **a software system — pipeline, service, schema, module boundary** → follow the repo's house style plus the genre-independent contract; see the note under *Artifact Router*. Read `references/decision-record.md` only if the durable output is the choice rather than the specification.

## Operating Rules

- Design docs are living documents. Every file carries a `Status` line and a dated revision log.
- **Declare the lifecycle policy.** Assign `maintained-current` while a design
  governs the current method, workflow, or decision; keep its revision log
  `append-only`. Assign `frozen-with-supersession` only when the repository
  intentionally preserves an accepted milestone snapshot. Never treat a
  temporary draft path as the durable destination.
- One decision record per subject area, revised in place as the design evolves. Never create a sibling record for an iteration of an existing decision; reserve new records for new subject areas or genuine reversals (supersession).
- Do not invent data sources, equations, parameter values, or dependency names. Use `<PLACEHOLDER>` when unknown.
- Record alternatives seriously. A design doc without alternatives considered is an announcement, not a design.
- **Separate the normative contract from its rationale.** The body carries what is currently true and binding — decisions, interfaces, invariants, consequences, validation plan — while superseded alternatives and round-by-round argument accrue to the companion audit record where one exists (a review record, a decision log, the revision history), cited by stable ID. Declare the normative body's size budget when the document is created — and **set it from the target repo's existing accepted designs** (`wc -l` the two or three closest precedents), not from an a-priori guess: a budget below the house range is not restraint, it is a number the document will silently break. When a revision would grow the body by accretion, relocate the superseded text instead of stacking new text on top of it. A design that outgrows the code it governs inverts the reading order: readers read the design instead of the implementation, and it drifts unnoticed. (Evidence: a reviewed design reached 2,579 lines for a ~1,500-line change, grown by four review rounds that each added rather than replaced.)
- **Compress by relocation, not by rewriting.** When a landed document must shrink, move whole superseded sections out and keep every retained passage verbatim — schemas, formulas, interface contracts, and the validation plan especially. Preserve decision IDs and emit a decision-to-section map so a later reader can tell deliberate pruning from contract drift. Compression that paraphrases normative text is a new version and needs the same approval the original had; a large "editorial" rewrite of an approved document is an unreviewed authoring pass wearing an editorial label.
- Keep decisions falsifiable. Consequences must name observable effects, not aspirations.
- If a method spec lacks a validation regime, a workflow spec lacks handoff artifacts or quality gates, or a decision record lacks a consequences section, the doc is incomplete — flag it.
- Before handing a draft to the user, self-review it with fresh eyes and fix inline: unintended placeholders or vague requirements (a deliberate `<PLACEHOLDER>` stays; a stray TBD does not), sections that contradict each other, scope too broad for a single implementation effort, and requirements readable two different ways.

## Minimal Workflow

1. Identify the genre(s): method spec, workflow spec, decision record, or a combination.
2. For a decision record, run the overlap check first: scan the repo's decision-record index for an existing record covering the same subject area, and if one exists revise it (body + revision log) instead of creating a new numbered record. Details in `references/decision-record.md`.
3. Select the lifecycle policy and placement separately. A repo's documented
   folder grammar wins. Draft in its working-docs area only while the document
   is `temporary`; before acceptance, promote a maintained-current method or
   software-system spec to its reference area, a reusable workflow spec to its
   workflow area, a decision record to its decisions area, or a frozen
   milestone snapshot to its milestone area. Where no grammar exists, use
   `dev/drafts/`, `dev/reference/`, `dev/workflows/`, `dev/decisions/`, and
   `dev/milestones/` respectively.
4. Follow the selected reference file for structure, file naming, and defaults.
5. Update every live link during promotion so no durable artifact depends on a
   temporary path.
6. Cross-link when multiple genres apply: the decision record references the method or workflow spec it depends on, and vice versa.

## Verification

- Confirm the selected genre matches the user cue and change scope.
- Confirm the lifecycle policy is explicit, the accepted destination matches
  it, and no durable link points into a temporary working-docs area.
- Confirm the body holds only current normative content, with superseded alternatives and argument relocated to the audit record; for a compression pass, confirm decision IDs survived and retained passages are verbatim.
- Check status, date, context, alternatives, decision, consequences, validation, and revision log are present as required by the selected reference.
- For workflow specs, confirm stages, actors, handoff artifacts, gates, validation, alternatives, and open questions are explicit.
- For multi-agent workflow specs, confirm every stage has a role owner and that skills are listed only as supporting procedures, not as stage owners.
- Flag invented data sources, equations, parameter values, or dependencies.
- Report placeholders, unresolved assumptions, and residual risk.

## Output

- Create or revise the selected design document at the expected path and summarize status, selected genre, alternatives, validation, and open issues.
- Hand meaningful changes to this skill itself to `skill-maintenance` for a verification review.

## References

- `references/method-spec.md` — method spec structure and defaults.
- `references/workflow-spec.md` — workflow and capability-pipeline spec structure and defaults.
- `references/decision-record.md` — decision-record structure and defaults.
- `project-reference-docs` — maintained-current project references rather than
  design rationale.
