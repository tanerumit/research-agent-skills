# Current-State Reference

Load this reference before authoring or substantially refactoring an in-scope
`maintained-current` document.

## Start with the reader contract

Write a one-sentence working contract:

> The primary reader is `<reader>` and loads this document to answer
> `<one current question>`.

Keep the sentence in working notes or artifact metadata when the repository has
a suitable convention. It need not become visible prose.

Treat the document as one load unit. Split when a section:

- serves a materially different reader;
- answers a question that is useful independently;
- changes on a different cadence from the rest;
- has a different canonical authority; or
- causes readers or agents to load substantial unrelated material.

A shared subject is not enough to keep material together. Boundaries follow
reader questions and update behavior.

## Set the load budget

Choose and record:

- the measurement: tokens for agent-consumed text, otherwise words, lines, or
  bytes;
- the limit;
- the evidence: an actual consumer limit or the nearest accepted peer
  documents;
- the review threshold, normally before the limit is reached; and
- the current measured size.

Do not hide the budget inside narrative prose. Put it in the repository's
documentation index, audit record, or other declared metadata location.

When no precedent or consumer limit exists, declare a provisional budget and
treat exceeding it as a structural review trigger. Do not compress unrelated
material into denser prose merely to pass the count.

## Build the canonical-source map

Map volatile claims before drafting them.

| Document content | Preferred authority | Documentation treatment |
|---|---|---|
| Commands and flags | Executable command surface and tests | Summarize the task and link to the authoritative interface |
| Configuration fields and defaults | Schema, parser, or validated configuration | Document relationships and non-obvious consequences; avoid copying complete schemas |
| Component and module topology | Current source tree, package metadata, and integration tests | Describe stable boundaries; verify names and dependencies |
| State transitions and invariants | Tests, state model, or executable validation | Explain meaning and navigation; keep exact machine rules canonical in executable form |
| Human convention without executable enforcement | The maintained reference or declared policy | State the convention precisely and identify its owner |
| Generated inventories | Generator and generated output contract | Regenerate rather than hand-maintain parallel lists |

Keep a compact source map near the relevant section or in the repository's
declared documentation metadata. A useful map identifies the claim group,
authority, and verification method.

Do not make prose canonical for a detail already pinned more strongly by code,
tests, a schema, or configuration. Use prose to explain meaning, relationships,
exceptions, and where to verify.

## Structure the current answer

Use only the sections needed for the reader question. A common current-reference
shape is:

1. Scope and reader question.
2. Current model, convention, or operating contract.
3. Component or concept lookup sections.
4. Canonical sources and verification cues.
5. Links to separate rationale, API, tutorials, tasks, and historical records.
6. Known verification gaps.

This is a decision aid, not a universal template. Omit any section that does not
serve the primary question.

For current architecture descriptions, include present components, boundaries,
interfaces, dependency direction, and relevant invariants. Route alternatives,
decision rounds, and consequences to `design-document`.

For operational references, optimize for lookup. Group commands and states by
the decision a maintainer is making, not by the date or task that introduced
them.

## Maintain by replacement

When behavior changes:

1. Find the section that owns the affected claim.
2. Verify the new state against its canonical source.
3. Rewrite that section as one coherent current account.
4. Remove the superseded description.
5. Route durable historical evidence under `history-and-archaeology.md`.
6. Recheck nearby claims that share the same authority.

Avoid these accretion patterns:

- "Update," "new behavior," or dated amendment sections;
- parallel old and new architecture descriptions;
- review-round commentary embedded beside the resulting rule;
- stale migration instructions retained after no supported reader needs them;
- duplicated inventories copied from executable sources; and
- "last updated" labels used instead of verification.

A past fact may remain only when it changes what the reader does now. Phrase it
as a current constraint and point to the historical record for evidence.

## Split safely

Before splitting:

1. Inventory headings, explicit anchors, and inbound references.
2. Group sections by reader question and update cadence.
3. Assign one lifecycle policy and load budget to each resulting document.
4. Preserve stable anchors where the format supports them.
5. Update known inbound references.
6. Publish a compact map from each old heading to its new document and heading.
7. Keep the map at the former entry point or the repository's canonical
   documentation index.
8. Run forward and reverse staleness checks on every resulting document.

Do not preserve obsolete prose solely to keep an anchor alive. Preserve the
navigation contract through a supported stable anchor, an updated link, or the
old-to-new map.

## Completion evidence

Report:

- reader and primary question;
- lifecycle policy;
- load budget, method, and measured size;
- source-map coverage and gaps;
- sections replaced or split;
- historical material and its destination;
- anchor and inbound-link results; and
- forward and reverse staleness results.
