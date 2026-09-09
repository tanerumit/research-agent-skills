---
name: task-brief
description: >
  Use when creating a structured agent-ready assignment brief. Trigger when
  the user says task brief, task pack, implementation brief, assignment
  brief, handoff brief, patch only, or a copy-paste prompt to paste into
  Claude Code or Codex. Invoke when future work needs scoped files,
  constraints, validation, and acceptance criteria.
theme: agent-system
version: v0.7.1
---

# Task Brief

## Scope

Forward-looking assignment briefs for agents or contributors, including task goal, file scope, constraints, validation, acceptance criteria, an optional patch-only output mode, and complexity routing plus artifact vs inline-prompt delivery for larger agentic assignments.

## Non-Goals

- Use `design-document` for substantive methodology, architecture, ADRs, or method specs.
- Use `project-reference-docs` for maintained-current project documentation
  that outlives the assignment and answers a recurring reader question.
- Use the target repository's retrospective template or conventions for
  look-back analysis after work is complete.
- Use `design-audit` for interactive review of existing workflows or code.
- Do not invent file paths, validation commands, or identifiers; use placeholders when unknown.
- Treat the role/skill boundary as format versus delivery: roles may execute the brief; this skill writes the brief contract.

## When To Use

A lean markdown brief that assigns a well-scoped unit of work so an agent or contributor can execute it without further clarification. Forward-looking: bounds the task before the work happens.

Optional sub-mode: render as a patch only (diff + validation, no prose).

Do not use this skill for:

- deeper methodological or architectural design → use `design-document` (`method spec` or `decision record`)
- look-back on completed work → use the target repository's retrospective
  template or conventions

## Router

- **"task brief" / "task pack"** → read `references/task-brief.md` and produce the brief. ("task pack" is the legacy trigger and is retained for back-compat.)
- **"patch only"** → read `references/task-brief.md` for context, then `references/patch.md` to render the response as a diff with validation only. Patch-only is an *output mode* of task brief, not a separate artefact type.
- **copy-paste / inline prompt** → read `references/task-brief.md` for context, then `references/inline-prompt.md` to emit a self-contained prompt naming executor, runtime, first-read files, authority boundaries, and first stop. Inline-prompt is a *delivery mode* of task brief, not a separate artefact type.

## Operating Rules

- Do not invent validation commands, file paths, or identifiers. Use `<PLACEHOLDER>` when a required value is unknown.
- Do not pad task briefs beyond the needed level of detail.
- Do not include full code unless it removes genuine ambiguity.
- If the assignment file conflicts with the direct user request, follow the user request and state the override.

## Minimal Workflow

1. Classify complexity before formatting (`references/task-brief.md` § Complexity gate): one bounded unit → normal brief; unresolved architecture → hand off to `design-document` first; several independently verifiable subsystems → master brief (`references/task-brief.md` § Master brief structure) plus per-phase briefs.
2. Choose the delivery mode: `artifact` (saved beside the work, default) or `inline-prompt` (copy-ready prompt). Identify whether the output shape is a plain `task brief` or a `patch only` rendering.
3. Identify the project context and any assignment file or governing instructions.
4. Follow the selected reference file(s) and apply the required format, defaults, and constraints. For complex briefs, partition Allowed scope (permitted / approval-gated / forbidden), add numbered human gates, and specify the validation ladder.

## Verification

- Confirm the brief names target files, constraints, validation commands, and acceptance criteria where known.
- Confirm every runtime property the task claims carries a falsifier — the observation that would disprove it and the command that produces it — and that expensive validation rungs carry a frequency, not just a position in the ladder.
- Check that unknowns are explicit placeholders rather than invented facts.
- Confirm the complexity gate was applied: multi-subsystem programs are decomposed and unresolved architecture is routed to `design-document`, not packed into one brief. A decomposed program's master brief carries the subsystem map, sequencing with named blocking edges, and the phase brief index.
- For a decomposed program, confirm the union of the phases' Allowed scope covers the program's whole change surface — an unclaimed directory is found by comparing that union against the tree, never by reading the phase rows one at a time.
- Confirm every count or scope boundary a brief states is dated and carries the command that produced it, and that the executor is told to re-measure.
- For complex briefs, confirm Allowed scope is partitioned and numbered human gates state where to pause, and that a `Commit plan` is present whenever a commit boundary carries a correctness property (moves/renames, staged landings, contract renames, attribution-critical sequences) and absent otherwise.
- Verify patch-only output contains only the requested diff and validation shape; verify an inline prompt names executor, runtime, first-read files, authority boundaries, and first stop.
- For a brief handed over at `design-review-loop` stage 7, confirm the accepted design's claim-to-falsifier mapping is carried into the brief's validation ladder.
- Report assumptions, missing context, and residual risk.

## Output

- Produce the requested task brief or patch-only response using the selected reference format.
- State any user-request override of an assignment file.

## References

- `references/task-brief.md` — required brief structure, defaults, constraints, complexity gate, master brief structure, and delivery modes.
- `references/patch.md` — patch-only output mode.
- `references/inline-prompt.md` — inline-prompt delivery mode (self-contained copy-ready prompt).
- `project-reference-docs` — durable current-state reference outcomes rather
  than forward-looking assignments.
