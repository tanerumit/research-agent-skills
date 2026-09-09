# Inline-prompt delivery mode

A self-contained, copy-ready prompt that carries a task brief directly to an agent (Claude Code, Codex, or similar) with no saved artifact. Use when the user wants a prompt to paste into an agent rather than a file stored beside the work.

This is a *delivery wrapper* around the task brief, not a separate artefact type. The brief's content and headings still apply (see `task-brief.md`); this file governs the framing an inline prompt must add because nothing external supplies context.

## When to use

- The user asks for a prompt to paste into Claude Code, Codex, or another agent.
- The work has no governing project workspace to store an artifact in, or the user explicitly wants the assignment inline.

For a saved assignment stored with the governed work, use the default `artifact` mode in `task-brief.md` instead.

## What an inline prompt must name up front

A saved brief can assume the reader already sits in the project with its ruleset loaded. An inline prompt cannot — it must state its own runtime context before the brief body:

- **Executor and runtime** — which agent and model runs this (e.g. "You are Claude Code running Opus 4.8 in `<repo>`").
- **Required first reads** — the canonical ruleset first (AGENTS.md / CONTRIBUTING.md / equivalent), then the task-context files, in order.
- **Authority boundaries** — the permitted / approval-gated / forbidden-generated partition of Allowed scope (see `task-brief.md`).
- **First stopping point** — where the agent must PAUSE for a decision before proceeding, and what that decision is.
- **Interaction expectations** — whether to work autonomously to the first gate or confirm each step.

## Structure

Emit the prompt as a single copy-ready block. Keep the task-brief headings; add the runtime framing at the top and fold stop behaviour into Task constraints.

```
You are <executor> running <model> in <repo/context>.
First read, in order: <canonical ruleset>, then <task-context files>.
Work autonomously to the first gate; PAUSE there for the named decision.

Task Brief — <title>

### Context
### Goal
### Non-goals
### Allowed scope        # partitioned: permitted / approval-gated / forbidden
### Required changes (checklist)
### Validation           # the validation ladder that applies
### Acceptance criteria
### Task constraints      # numbered human gates: where to PAUSE and what decision is needed
```

## Constraints

- Output only the copy-ready prompt — no preface or trailing explanation around the block.
- Name the executor, runtime, and first-read files explicitly; do not assume the pasting agent inherits any project context.
- State the first stopping point as an explicit PAUSE with the decision required, not an open-ended "check with me".
- Use `<PLACEHOLDER>` for any unknown executor, model, path, or command rather than guessing.
