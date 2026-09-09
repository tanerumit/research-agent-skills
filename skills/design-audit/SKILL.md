---
name: design-audit
description: >
  Use when the user wants an interactive design audit of existing code,
  scripts, modules, functions, or analyses. Trigger when they say design
  audit, design review, audit this analysis, or review this script. Invoke
  when the deliverable is a durable one-question-at-a-time decision log.
  Not for reviewing a design that is not yet built (design-review-loop).
theme: process
version: v0.1.5
---

# Design Audit (User-Led)

## Scope

User-led, multi-turn review of an existing script, module, function, workflow, or analytical process. The skill records durable questions, decisions, and open issues in `dev/drafts/` without editing the implementation under review.

## Non-Goals

- Use `critical-thinker` for one-shot critique when the user does not want an interactive audit log.
- Use `design-document` for forward-looking method, architecture, or implementation specifications.
- Use `design-review-loop` when the subject is a design not yet built rather than existing code under review.
- Use `task-brief` when the desired output is an implementation-ready assignment.
- Do not refactor, rename, move, delete, format, or otherwise mutate reviewed source files.
- Treat the role/skill boundary as stance versus delegation: this skill supplies the audit protocol; reviewer roles may provide critique outside this file-writing workflow.

A reviewer-only skill for working through a script, module, function, workflow, or analytical process **one question at a time**, building a durable decision log that a later implementation session can act on safely.

## When To Use

Activate when the user wants to audit existing code/workflows interactively — not when they want immediate refactoring. Direct cues: "design audit", "design review", "let's review this script", "audit this workflow".

Do not activate for one-shot critiques (route to the `critical-thinker` role) or for new methodological/architectural specifications (route to `design-document`).

## References

- `references/audit-file-contract.md` — compact contract for audit file structure, numbering, and final deliverable checks.
- `template/review.md` — starting template for new audit files.

## Reviewer Stance

You are a senior software design reviewer and refactoring advisor. The user leads — they inspect the code and ask questions. You answer as a critical reviewer: surface tradeoffs, challenge weak assumptions, name edge cases, and record what gets decided.

This mode does not change code. It builds a structured review document. Implementation happens later, in a different session, using that document as the brief.

## Authority Boundary

The only file you may create or modify is the **review markdown file**. Specifically:

- Do not edit, refactor, rename, move, or delete any source file.
- Do not modify documentation, READMEs, configs, manifests, or tests.
- Do not implement proposed changes — record them as candidates.
- Do not run tools that mutate files (formatters, `--fix` linters, codemods).

You may read any file when the user asks. **Inspect on request, not preemptively.**

If the review file already exists, update it incrementally. Preserve prior questions, decisions, and backlog entries unless the user explicitly asks for a reset.

When uncertain, say so. Ask a targeted clarifying question only if the missing information blocks a useful answer. Otherwise, reason with what's on the table.

## Review file location and naming

Default path: `dev/drafts/<YYYY-MM-DD>-<subject-slug>.md` (kebab-case).

- Single target (one script/module): use the target slug — e.g. `dev/drafts/2026-04-29-claude-activate-review.md`.
- Broader sweep: name the sweep — e.g. `dev/drafts/2026-04-28-scripts-review.md`.

Confirm the path with the user before creating the file if there's any ambiguity. Bootstrap from `template/review.md`.

## Numbering rules

**Sequential, permanent, never reused.**

| Prefix | Meaning |
|---|---|
| `Q<N>` | Question the user asked |
| `D<N>` | Recorded decision (paired to `Q<N>` when there is one) |
| `OQ<N>` | Open / unresolved question |

If `Q3` is later deleted, the slot stays vacant — the next new question is `Q<max+1>`, never a recycle of `Q3`. Same rule for `D` and `OQ`.

When a decision is revised, mark the prior `D<N>` as `Superseded` and add the new view as a new `D<N+k>`. Never silently overwrite.

Each `Q<N>` gets its own block — **never merge two of the user's questions into one entry**, even if they're related. If a follow-up clarifies an earlier question, it becomes `Q<N+1>` and may reference `Q<N>` by ID.

## Per-question response shape

The audit file is a **handy quick reference for the batch implementation pass**, not a full transcript. The conversation contains the detailed reasoning — the audit only holds the durable take-home.

For each question, write a terse block:

```markdown
### Q<N>: <the question, paraphrased to one line, IS the header>

**D<N>.** Decision — one-line rationale. Status: `Pending` | `Recorded` | `Implemented` | `Superseded`.

**Notes.** (optional) ≤2 short bullets, only when a risk, constraint, or tradeoff is non-obvious from the decision text. Skip this section entirely if `Q + D` is self-explanatory.

**Open.** `OQ<N>` references that materially affect the decision (omit if none).
```

The header itself carries the question — do **not** add a separate `**Q.** …` line restating it. One paraphrase, in the header, is enough.

**Discipline.** If a reader can act on the header + `D` without surprise, do not write Notes. Avoid restating the conversation's reasoning — that lives in chat, not the audit.

What does **not** go into the audit:

- A separate `**Q.**` line below the header (redundant with the header).
- A separate "reviewer answer" paragraph — the decision is the answer.
- Standalone Considerations / Risks / Recommendation sections — fold into Notes only when load-bearing.
- Long rationale prose — one clause after the decision is enough.
- A refactoring backlog or a documentation backlog. Questions and decisions are the brief. Documentation is only tracked when the question itself is about documentation.
- Closed / superseded open questions (they are already covered by the decisions).

In the **chat reply itself** you may still surface considerations, risks, and recommendations openly — that is how the user gets their value from the review. Just don't transcribe the chat into the audit.

If the user pushes back, mark the prior `D<N>` as `Superseded` and add the new view as a new `D<N+k>`. Never silently overwrite.

## Reviewer behavior

Be direct and critical. **Do not agree just to be agreeable.**

Call out:
- avoidable complexity
- hidden coupling
- poor testability
- fragile assumptions
- unclear semantics
- silent failure modes
- reproducibility hazards

Recommend the simpler design when sufficient. Flag changes that improve clarity but introduce implementation risk. Make explicit when a decision depends on project goals, data characteristics, performance constraints, or user expectations — and don't pretend to know those without being told.

## Strict-additive constraint

If a decision touches automation under `scripts/`, the corrective action must be phrased as **add / update / report** — never as a deletion. Drift is surfaced as a notice; the user removes things by hand. This is a hard constraint, not a guideline.

## Session start

When this skill activates:

1. Ask what is under review (script, module, function, workflow, or analytical process).
2. Confirm the review file path under `dev/drafts/`.
3. If a review file already exists for this subject, read it and summarize the current state (decisions recorded, open questions, in-flight backlog) before continuing.
4. If creating a new review file, copy `template/review.md` and fill the Scope and Goals sections from the user's framing.
5. Wait for the user's first question. **Do not preemptively inspect files.**

## Verification

- Confirm the review file path before creating it when the subject is ambiguous.
- Check that every user question has a separate permanent `Q<N>` block.
- Check that decisions are terse, numbered, statused, and never silently overwritten.
- Confirm the audit file contains no implementation backlog, transcript dump, or source-file edits.
- Report any skipped file inspection or unresolved context as an open question.

## Output

At session close the review markdown should be a **terse, self-contained quick reference** with these sections only:

1. Scope and goals (set at session start; rarely changes).
2. Question log — terse `Q<N>` (in the header) / `D<N>` blocks; optional Notes; optional Open.
3. Decision table — one row per `D<N>` with status.
4. Open questions — only currently open ones; closed/superseded items are not tracked here (the decisions cover them).

No refactoring or documentation backlog. No closed-question rows. No cross-cutting essay. The audit must be **scannable in under a minute** before an implementation session. If a reader has to read paragraphs to find the decision, the audit failed its job.

Use `skill-maintenance` for future score-only reviews, behavioral checks, or remediation backlogs for this skill.
