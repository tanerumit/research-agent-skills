# History and Archaeology

Load this reference when a current document contains, inherits, or appears to
need historical evidence, obsolete implementation detail, incident narrative,
review discussion, or migration archaeology.

## Separate current truth from evidence about the past

A maintained-current reference answers what is true now. Historical material
answers why, when, or under which former state something happened.

For each historical passage, ask:

1. Does this fact change the reader's next action under the current system?
2. Does it provide evidence that must remain recoverable?
3. Is it merely the route by which the author discovered the current answer?

If it changes the next action, rewrite it as a present-tense constraint and
link to the evidence.

If it must remain recoverable but does not change the current action, relocate
it to the appropriate durable record.

If it only explains the author's discovery process, remove it from the durable
documentation.

## Route by evidence type

| Material | Destination |
|---|---|
| Alternatives, rationale, consequences, or decision reversal | `design-document` |
| Release-by-release changes | Existing changelog or release-history convention |
| Incident sequence, impact, diagnosis, and remediation | Existing incident or postmortem convention |
| Review comments, dispositions, and round-by-round discussion | Review ledger or audit record |
| Measurements, experiments, and validation runs | Existing analysis, lab-record, or validation convention |
| Implementation assignment, unfinished follow-up, or acceptance criteria | `task-brief` or the repository's task system |
| Obsolete accepted artifact that must remain citable | `frozen-with-supersession` artifact with an explicit successor |
| Exploratory notes with no durable contract | `temporary` working area |
| Current placement decision for any of the above | `project-system` |

Use the target repository's declared artifact grammar. Do not invent an
"archive," "history," or "old docs" directory during cleanup.

## Keep action-changing history compact

Retain a historical fact in a current reference only when it changes present
behavior. Convert narrative to an operational statement.

Prefer:

- Existing identifiers require translation before comparison.
- Legacy names remain supported only through the declared compatibility layer.
- Reintroducing the retired configuration shape would violate the current
  invariant.
- Older records use a superseded unit and require conversion before reuse.

Route the incident, date, rejected alternative, or migration chronology to the
evidence record. The current reference should not retell it.

## Recognize archaeology bloat

Relocate or remove:

- dated "what changed" sections in a maintained-current document;
- crossed-out or explicitly labelled obsolete instructions;
- several generations of architecture presented side by side;
- review-round appendices whose decisions are already integrated;
- incident stories used to justify a rule already stated clearly;
- migration tables for versions no supported reader still handles;
- comments such as "previously," "used to," or "as of the last refactor" that do
  not alter the current action; and
- copies of old files preserved inside a current guide.

Do not replace these blocks with a compressed historical narrative. Route the
evidence or remove non-durable authoring residue.

## Recover uncertain history safely

When archaeology is needed to verify the present:

1. Start from current executable and declared policy authorities.
2. Use version history, prior records, and review evidence to explain
   discrepancies.
3. Distinguish recovered fact from inference.
4. Mark unresolved claims and name the missing authority.
5. Keep the resulting current statement separate from the recovery notes.

Do not infer a current contract solely because an old document said it once.
Current code, tests, schemas, configuration, and explicit policy outrank stale
prose unless the repository declares otherwise.

## Retire and supersede without erasure

Do not delete a material historical artifact as a side effect of cleaning a
current reference.

When an obsolete artifact must remain evidence:

1. Classify it `frozen-with-supersession`.
2. Preserve its body.
3. Mark its status using the repository's established metadata.
4. Identify the maintained successor.
5. Update indexes and inbound links so readers reach the current artifact first.
6. Keep citations to the historical artifact valid when they intentionally
   refer to that former state.

When only individual passages need relocation, preserve them in the appropriate
record and replace the current document's passage with the present rule plus a
concise evidence pointer.

## Report the routing

For every material relocation, report:

- the historical material type;
- whether it changes a current action;
- its lifecycle policy;
- its destination artifact class;
- whether a repository placement decision remains; and
- whether inbound citations or anchors constrain retirement.
