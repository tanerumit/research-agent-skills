# Maintained references

Load when writing, restructuring, or auditing a document readers consult for the current answer: a maintainer guide, a convention reference, a current architecture description, or an operational reference. For a routine edit, the sections on structure and wording are enough.

## One reader, one question

State the contract before writing: the primary reader is X, and opens this document to answer one current question. It need not appear in the text.

Treat the document as one unit that is read whole. Split it when a section serves a different reader, answers a question that is useful alone, changes on a different cadence, has a different authority, or makes readers load much unrelated material. A shared subject is not a reason to keep material together.

## Map the authorities

Before drafting a volatile claim, find what pins it more strongly than prose can.

| Content | Authority | What the document does |
|---|---|---|
| Commands and flags | The command interface and its tests | Describe the task; link to the interface |
| Configuration fields and defaults | Schema, parser, or validated configuration | Explain relationships and non-obvious consequences |
| Components and modules | The source tree, package metadata, integration tests | Describe the stable boundaries; verify names |
| States and invariants | Tests or executable validation | Explain meaning; leave the exact rule executable |
| A convention nothing enforces | This reference, or a declared policy | State it precisely and name its owner |
| Generated inventories | The generator | Regenerate; never hand-maintain a parallel list |

Prose is authoritative only for what nothing stronger pins: meaning, relationships, exceptions, and where to verify.

## Structure

- Start a small collection flat, with an index that maps reader questions to the files that own them. Add subfolders only for a real maintenance boundary. Never create a file per task, date, or revision.
- Open with two or three sentences on the topic and when to use the document, then headings around reader questions:
  - **Procedure:** when to use it, prerequisites, steps, expected result, common problems.
  - **Architecture:** purpose, components and their relationships, behaviour and interfaces, constraints, links to implementation and verification.
  - **Convention or policy:** scope, rules, examples, exceptions beside the rule they qualify, how to check compliance.
- A document that accumulates entries (an index, a list, a log) keeps three layers in this order: one or two opening lines on what it is and what belongs in it; the entries; and a labelled closing section with the rules for adding and keeping entries. Keep upkeep rules out of the opening, where they blur orientation with instruction.
- Keep a brief reason and the practical consequence beside the rule they explain. Detailed alternatives and decision history belong to `design-document`.
- A `Last updated` field records a substantive revision. Do not advance it for a move or a formatting change, and do not treat it as verification.

## Wording

- Present tense for implemented behaviour; direct instructions for procedures. Name the actor: "The runner checks the input files."
- "Must" for requirements, "should" for recommendations, "may" for supported options. An editorial pass must not strengthen or weaken an obligation.
- Remove approval labels, authoring commentary, worker assignments, review-round narration, and summaries of completed tasks. State the resulting rule.
- State each limitation where it affects a decision. Shortening must keep conditions, exceptions, side effects, and recovery information.

Before: "Owner approved the fallback. We added it after the first run failed; worker 2 completed the retry tests."

After: "If the preferred source is unavailable, the reader tries the configured fallback. It reports an error when neither is available."

The rewrite needs evidence for both branches. Do not infer behaviour from approval language.

## Maintain by replacement

When behaviour changes: find the section that owns the claim, verify the new state against its authority, rewrite the section as one coherent account, remove the old description, and recheck nearby claims that share the authority. Move durable historical evidence as `history-and-supersession.md` describes.

A past fact stays only when it changes what the reader does now. Write it as a present constraint.

## Split safely

1. Inventory headings, explicit anchors, and inbound references.
2. Group sections by reader question and update cadence.
3. Preserve stable anchors where the format supports them, and update known inbound links.
4. Leave a heading map at the old entry point when updated links cannot preserve navigation.
5. Check each resulting document against its sources and consumers.

Do not keep obsolete prose only to keep an anchor alive.

## Size

Set a reading budget only when size or a consumer limit is a real constraint. Record the measure, the limit, and the current size in the task record or the response. A breach is a prompt to review the structure, not to compress unrelated material.

## Staleness audit

For an explicit audit, check in both directions and record evidence; mark an item unverified instead of assuming it passes.

**From the document to its authorities**

- Every local link, referenced file, and heading anchor resolves, and each target in a tracked document is itself tracked.
- Named components, states, fields, and commands match their current authority.
- Documented commands were run where safe, authorized, and proportionate; list those not run.
- Examples and lookup tables describe supported behaviour.

**From the authorities back to the document**

- New or renamed elements the document omits.
- Removed elements the document still presents as current.
- Source changes since the document was last verified, where version history allows.
- Generated or auto-loaded configuration that changes the behaviour the prose describes.
- Whether the document's stated boundary still holds as the project has grown.

Report the reader and question, the claims without a clear authority, the content replaced, moved, or removed, and the link and anchor results.
