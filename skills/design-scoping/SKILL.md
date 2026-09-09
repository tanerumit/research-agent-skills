---
name: design-scoping
description: >
  Use when a proposed feature, tool, workflow, capability, or analysis is not
  yet pinned down and intent must be explored before design or implementation.
  Trigger when the user says brainstorm this feature, explore this idea, think
  this through, scope this out, or help me figure out what to build — or when
  a build request leaves purpose, constraints, or success criteria unstated.
  Invoke before design-document or task-brief when requirements are
  unconfirmed. Not for research ideation (scientific-exploration),
  existing-code review (design-audit), or the durable spec (design-document).
theme: process
version: v0.1.3
---

# Design Scoping

## Scope

Interactive intent-exploration for new work: turn a loosely stated idea into
confirmed purpose, constraints, success criteria, and a chosen approach through
short collaborative dialogue. The deliverable is a *confirmed design
understanding*, handed to `design-document` (durable spec) or `task-brief`
(bounded assignment) — this skill does not produce the durable artifact
itself. Core techniques were adapted, by citation, from a retired upstream
ideation skill ([@vincent-brainstorming-2026](references/bibliography.md#^vincent-brainstorming-2026)).

Called by `design-review-loop` at intake (stage 0), which runs this dialogue
for new-direction or underspecified work before the design is drafted.

## Non-Goals

- Use `design-document` for the durable method spec, workflow spec, or
  decision record once the design is confirmed.
- Use `design-audit` for user-led interactive review of *existing* code,
  scripts, or workflows.
- Use `task-brief` when the work is already well-specified and needs a
  scoped implementation assignment, not exploration.
- Use `scientific-exploration` for research ideation —
  hypotheses, gaps, interdisciplinary directions.
- Use the `critical-thinker` role for one-shot critique of an existing plan
  or argument.
- Treat the role/skill boundary as protocol versus persona: this skill
  supplies the elicitation protocol; any role (or the main session) may run
  it while exploring new work.
- Do not gate implementation behind this skill. Elicitation is for genuine
  uncertainty, not ceremony; a fully specified request needs at most a
  one-message confirmation of understanding.

## Operating Rules

- **Scale to the uncertainty.** When purpose, constraints, and success
  criteria are already clear from the request and repo context, restate them
  in one message and move on. Run the full elicitation loop only when they
  are genuinely open.
- **Explore context before asking.** Check files, docs, and recent commits
  first; never ask the user something the repository already answers.
- **Decomposition check before detail questions.** If the request spans
  multiple independent subsystems, flag that first and help split it into
  sub-projects — do not spend questions refining details of work that needs
  decomposition. Each sub-project then gets its own elicitation → spec cycle.
- **One question at a time.** Prefer multiple-choice options when the answer
  space is enumerable; open-ended is fine otherwise. If a topic needs more
  exploration, break it into successive questions.
- **Target purpose, constraints, and success criteria** — the three things
  the design cannot proceed without.
- **Propose 2–3 approaches before settling.** Present trade-offs
  conversationally, lead with a recommendation and the reasoning for it.
- **Present the design in sections scaled to complexity** — a few sentences
  when straightforward, a short passage when nuanced — and confirm each
  section before moving to the next.
- **Apply YAGNI.** Strip features the confirmed purpose does not need; say
  what was cut and why.
- **In existing codebases, follow existing patterns.** Include targeted
  improvements only where existing problems affect the work at hand; leave
  unrelated refactoring out of the design.
- **Self-review before handoff** — look at the confirmed design with fresh
  eyes and fix inline: leftover placeholders or vague requirements; sections
  that contradict each other; scope too broad for a single implementation
  effort; requirements readable two different ways.

## Workflow

1. Read the request and repo context; decide whether elicitation is needed at
   all (see proportionality rule). If not, confirm understanding and hand off.
2. Run the decomposition check; split multi-subsystem requests first.
3. Elicit one question at a time until purpose, constraints, and success
   criteria are confirmed by the user — not assumed.
4. Propose 2–3 approaches with trade-offs and a recommendation; let the user
   choose.
5. Present the design in sections, confirming each.
6. Run the self-review checklist; fix findings inline.
7. Hand off: `design-document` when the why must outlive the commit
   (method spec, workflow spec, ADR); `task-brief` for a bounded
   implementation assignment; or proceed directly to implementation for
   small, fully confirmed work.

## Verification

- Confirm purpose, constraints, and success criteria were each explicitly
  confirmed by the user, not inferred silently.
- Confirm alternatives were surfaced before the approach was fixed.
- Confirm the handoff target matches the outcome: durable spec →
  `design-document`; bounded assignment → `task-brief`.
- Use `skill-maintenance` for future score-only reviews or behavioral checks
  of this skill.

## Output

- State the confirmed purpose, constraints, and success criteria; the chosen
  approach with the alternatives considered; the handoff taken
  (`design-document`, `task-brief`, or direct implementation); and any open
  questions.
- Label the confirmed approach as a choice, not a validated method: this
  dialogue never reviews scientific or methodological soundness. Where the
  design carries domain content, route it to `design-review-loop` stage 1b
  for that review before the framing gate.

## References

- `references/bibliography.md` — source citation for the adapted techniques.
