# Lean Project Instructions Template

Use this skeleton when creating or substantially pruning `AGENTS.md`. Delete
every optional section or placeholder that does not pass the single gate:
would the agent likely make a mistake without it?

```markdown
# AGENTS.md

> **Canonical.** Source-of-truth agent instructions for every runtime. Codex
> reads this file directly; `CLAUDE.md` imports it.

## Overview

<One to three sentences defining project purpose and instruction scope, or a
pointer to README.md when it already does this.>

## Instruction boundary

Keep this file to repo-specific rules that change an agent's action before it
opens another file: exact verification entry points, non-obvious guardrails,
and `read when` pointers.

- Put current architecture, maintainer guidance, conventions, and operational
  lookup in the repository's maintained-current reference area.
- Put reusable procedures in workflow documents and rationale in decision
  records.
- Put chronology in logs or frozen records and unfinished material in the
  repository's temporary working area.
- Link to those artifacts with a trigger cue instead of copying them here.

## Repo Map

<Only non-obvious paths an agent must identify before choosing where to work.>

## Key Commands

<Only exact commands an agent needs to verify its own changes.>

## Repo-specific rules

<Only rules an agent would likely violate. Reference maintained-current
convention or operational documents instead of reproducing them.>

## Workflow

- <Only procedures that apply in nearly every session.>
- Report files changed, exact checks run, outcomes, and unresolved risks.

## Hard Constraints

<Only project-specific rules whose violation would be catastrophic or difficult
to reverse. Use IMPORTANT on at most one to three rules.>

## References

- `README.md` — read for first-encounter orientation.
- `<current-reference>` — read when <specific task condition>.
- `<workflow-or-decision-record>` — read before <specific operation>.
```

Omit `Repo Map`, `Repo-specific rules`, `Hard Constraints`, or any other section
when it would contain only generic defaults. The short `Instruction boundary`
block earns its place when the repository has multiple document classes or has
previously accumulated reference material in `AGENTS.md`; otherwise it may also
be omitted.

Do not scaffold an `Architecture` section, dependency inventory, task-history
section, or board mini-manual. Those headings invite content that belongs in a
maintained reference, executable manifest, durable record, or task system.

When the repository also carries `CLAUDE.md`, keep its entire shared contract
to the canonical import:

```markdown
# CLAUDE.md

@AGENTS.md

## Claude Code notes

Use the imported `AGENTS.md` as this repository's shared instruction source.
Add only genuinely Claude-specific behavior here.
```
