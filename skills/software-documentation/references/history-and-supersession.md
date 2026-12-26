# History and supersession

Load when a current document contains or seems to need historical material: obsolete detail, incident narrative, review discussion, migration notes, or an older version of itself.

## Lifecycles

A document follows one update rule. If a file mixes them, split it.

| Lifecycle | Use when | Update rule |
|---|---|---|
| Maintained current | Readers expect the latest correct answer | Revise in place; replace superseded content |
| Append-only | The sequence of entries is the evidence | Add entries; correct by appending |
| Frozen with supersession | The document must remain evidence of an accepted or published state | Keep the body; name a successor |
| Temporary | It supports unfinished work and has no durable reader | Revise freely; promote, close, or discard |

`project-system` decides which lifecycle a project assigns and where each kind lives.

## Sort each historical passage

1. **It changes what the reader does now.** Rewrite it as a present constraint and link to the evidence. For example: "Older records use a superseded unit and need conversion before reuse."
2. **It must stay recoverable but changes nothing now.** Move it to the matching durable record.
3. **It only tells how the author found the answer.** Remove it.

| Material | Destination |
|---|---|
| Detailed alternatives, historical rationale, a reversed decision | `design-document` |
| Changes by release | The changelog or release history |
| Incident sequence, diagnosis, remediation | The incident or postmortem record |
| Review comments and their dispositions | The owning task |
| Measurements, experiments, validation runs | The analysis or validation record |
| Unfinished follow-up, acceptance criteria | `task-brief` or the task system |
| An obsolete accepted document that must stay citable | Frozen with supersession, with a named successor |
| Exploratory notes | A temporary working area |

Use the destinations the repository already has. Do not invent an "archive" or "old docs" directory during a cleanup, and do not replace removed history with a compressed retelling.

## Signs of accumulated history

Dated "what changed" sections; struck-through or labelled-obsolete instructions; several generations of an architecture side by side; review appendices whose decisions are already integrated; migration tables for versions nobody supports; "previously" and "used to" phrases that change no current action.

## Establishing the present from old records

Start from the current executable sources and declared policy. Use version history and older records to explain a discrepancy. Keep recovered fact apart from inference, and name the authority that is missing for any unresolved claim. An old document saying something once does not make it a current contract.

Check live callers as well as the document: scripts, error messages, and workflow comments should send readers to the current owner of the topic.

## Retire without erasing

Never delete a material historical document as a side effect of cleaning a current one.

1. Classify it frozen with supersession and keep its body.
2. Mark its status with the repository's established metadata and name the successor.
3. Update indexes and inbound links so readers reach the current document first.
4. Keep citations that deliberately refer to the former state valid.

For a sealed or byte-pinned record, put the status and successor in an editable index or an adjacent README. Do not alter the preserved body or recompute its hash.

Before shortening or deleting a record, read the cited sections and findings, not only filenames. Keep the measurements, tolerances, limitations, and stable IDs that are still needed, and keep a verified Git pointer to the full text. Age, length, or an archive-like path establishes neither that a record is disposable nor that it is immutable.
