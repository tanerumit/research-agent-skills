# Fencing and publication

Load before publishing an output artifact or checkpoint at the `managed` level,
or when diagnosing a superseded writer or a stray artifact.

## The fencing token

The `fencing_token` minted at `ready → running` is the run's single-writer
authorization. Every publication of an output artifact or checkpoint into the
output namespace, and every mutation of `run-state`, must present the current
token. A write carrying a retired or lower token is rejected, and because the
output inventory records the token that published each artifact, a rejected or
late write is auditable after the fact.

A token is only as strong as its check, and a plain filesystem checks nothing: an
`O_EXCL` claim file cannot stop a live, already-superseded process from writing
directly into an ordinary output directory. Separating *writing* from
*publication* is necessary but not sufficient, because an atomic rename and an
inventory CAS are still two operations — rename-then-CAS lets a superseded
executor overwrite active bytes before its CAS fails, and CAS-then-rename can
leave the inventory pointing at bytes that were never written, while token
retirement races the gap between them. The contract therefore removes the second
operation instead of ordering it: **final artifacts are immutable and
content-addressed, and publication is the inventory compare-and-set alone.**

## The three publication steps

A conforming `managed` realization commits an artifact in exactly three steps,
in this order:

1. **Write** the bytes into an **attempt-private staging location** — a
   sub-location of the namespace keyed by attempt and token.
2. **Seal** them into the namespace's **object store**, a write-once sub-location
   addressed solely by content digest, and make them durable. An object is never
   overwritten: sealing bytes whose digest already exists is a no-op, so a
   superseded executor's seal cannot alter anything a live attempt resolves.
   Sealing needs no token check precisely because the name is the content.
3. **Publish** by one compare-and-set on `run-state` that adds the artifact's
   inventory entry — logical name, digest, `attempt`, `fencing_token`. The CAS
   predicate conjoins the observed `state_revision` with the presented token
   being the record's current, live token, so a retired or lower token fails the
   predicate and the entry is never written.

Token validation, promotion, inventory update, and token retirement are therefore
all predicates or effects of a compare-and-set on the single `run-state` record,
serialized against one another by `state_revision`. No second storage mutation
remains to race: the bytes are durable and immutable before the CAS, and the CAS
is the only act that makes them current.

Committing an inventory entry before its object is durable is non-conforming, as
is any realization in which publication mutates a location a concurrent reader
resolves as current.

## Reading

Resolve *current* artifacts through the inventory and verify their digests.
Never resolve them by listing the namespace; a materialized path view of the
inventory is a derived convenience, never authoritative. This applies to readers,
resumers, and validators alike.

## Crash recovery follows from the commit order

- A crash **before sealing completes** leaves staged bytes carrying no digest
  name and no reference; they are quarantined at the next `failed → ready`.
- A crash **between sealing and the CAS** leaves a durable unreferenced object
  that is not current and cannot be read as a result. Re-publishing after resume
  is idempotent, because re-sealing the same bytes yields the same object name.
- A crash **during the CAS** either committed or did not, and is recovered by
  re-read. If it committed, step 2 guarantees the referenced bytes are already
  durable, so the inventory can never point at missing or stale content; if it
  did not, the previous case applies.

## Unreferenced versus uncovered

Objects that no inventory entry references are **unreferenced, not uncovered**:
they need no quarantine, because inventory resolution already makes them
non-current, and an adopter may collect them once no attempt can still reference
them.

The *uncovered* status and the quarantine duty apply to materialized path views
and to any bytes in the namespace outside the object store. **Direct executor
writes into the active namespace are non-conforming** and leave exactly that
residue, so they stay detectable, and resume verifies digests before any reuse.

## The superseded-executor case

When an owner closes an abandoned `running` attempt as `failed` with reason
`interrupted`, the token is retired in that same atomic transition. A previous
executor that is still alive can then no longer publish anything: its publication
CAS fails the token predicate rather than racing the new attempt, and whatever it
sealed remains an unreferenced object.
