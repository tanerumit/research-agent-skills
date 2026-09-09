# Audit File Contract

## Numbering

- Use permanent sequential IDs: `Q<N>` for questions, `D<N>` for decisions, and `OQ<N>` for open questions.
- Never reuse deleted or superseded numbers.
- Mark revised decisions as `Superseded` and add the replacement as a new decision.
- Give each user question its own block, even when it clarifies an earlier question.

## Question Blocks

Use this compact shape:

```markdown
### Q<N>: <one-line question>

**D<N>.** Decision — one-line rationale. Status: `Pending` | `Recorded` | `Implemented` | `Superseded`.

**Notes.** Optional; at most two bullets for non-obvious risk, constraint, or tradeoff.

**Open.** Optional `OQ<N>` references that materially affect the decision.
```

Do not add a second `Q.` line, reviewer-answer paragraph, transcript dump, standalone backlog, or long rationale.

## Final File

The closing audit file should contain only:

1. Scope and goals.
2. Question log.
3. Decision table.
4. Open questions.

Keep it scannable in under a minute before an implementation session.
