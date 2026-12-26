# Decision log

Keep a log as a concise handoff, not a transcript. Reuse the existing record and its format. Capture scope, evidence needed to understand the recommendation, consequential choices with rationale and status, and unresolved questions. Link supporting evidence rather than copying it. Carry limitations and validation needs forward.

Use stable question (`Q`), decision (`D`), and open-question (`OQ`) identifiers only when the existing log uses them or cross-references and repeated revisions make them useful. Preserve existing identifiers; allocate new ones above the highest used value and never reuse a retired number. When a decision changes, mark the earlier decision superseded and link its replacement rather than silently rewriting the history.

For a new record, simple bullets are sufficient unless stable identifiers help. A decision entry can be as small as:

```markdown
- D4 — Proposed: consolidate duplicate configuration readers into the existing loader.
  Reason: two precedence rules currently disagree. Depends on resolving OQ2 about legacy inputs.
```

Distinguish proposed, agreed, approved-for-implementation, implemented, and superseded states where relevant. Use the user's actual authorization for approval status and implementation evidence for completion status. Agreement on an individual choice does not approve the complete design. Close resolved questions with links to their decisions; keep the active open-question list limited to unresolved items.

Retain only enough context for the next reader to act without reconstructing the chat. Do not duplicate every question in a decision table, or create parallel backlogs and specifications. If the record grows into a durable design contract, hand that artifact to `design-document` and keep the log as its decision history or fold it into the existing revision record.
