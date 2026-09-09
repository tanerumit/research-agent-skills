# Namespace claims

Load before claiming or releasing an `output_namespace`, or when diagnosing a
`namespace_claimed` planning failure.

An `output_namespace` is exclusively owned by one `run_id`, and ownership is
established by an atomic claim, never by an observation. Exclusion on the exact
key alone is insufficient: concurrent claimants targeting `basin/run` and
`basin/run/output` would each find their own key unowned while authorizing
writes into one intersecting tree. Identity and overlap are therefore both
defined normatively.

## Canonical namespace identity

A namespace is identified by its **canonical key**: the segment sequence from
the managed project root to the namespace, canonicalized by the path rules of
the declared `canonicalization_id` (POSIX-separated, NFC-normalized, no `.` or
`..` segments, no drive letters or backslashes), with symbolic links resolved
before canonicalization. That deterministic form is what `output_namespace`
stores and what enters `intent_hash`, so it is identical across adopters and the
conformance vectors stay reproducible.

A managed root whose medium folds case or Unicode normalization must declare
that folding in its managed-root declaration. The declared folding governs
**claim-time overlap comparison only**, never a hashed value, so two canonical
keys the medium would map onto one location cannot both be claimed.

## Atomic exclusion over overlaps

A candidate key K conflicts with a live claim L when K equals L, when K is a
proper prefix of L (K is L's ancestor), or when L is a proper prefix of K (K is
L's descendant).

The claim is one compare-and-set at the **project-root claim authority** over its
live claim set: it succeeds only if no live claim conflicts with K in any of
those three senses, evaluated atomically with respect to concurrent claimants,
and on success it durably records `run_id`, `owner_id`, `intent_hash`, and the
claim time. Exactly one concurrent claimant can succeed. Tombstoned claims count
as live for this test. Sub-locations inside a claimed namespace — the object
store, attempt-private staging, and quarantine — belong to that claim and are
never separately claimable.

**A won claim is a precondition of `planned → ready`.** Two planners that both
observe an empty namespace can no longer both proceed: one CAS succeeds, the
other fails planning with `namespace_claimed` and must either target a different
namespace or abandon. Planning also fails if the namespace is unclaimed but
contains outputs with no matching manifest.

## The two claim disciplines

The contract specifies semantics, not mechanism, and a managed root declares
which of two conforming disciplines it uses.

- **Registry.** The root holds a claim registry and evaluates the prefix test
  inside one serialized operation — a unique-constraint insert over a normalized
  key set, a conditional if-none-match write, or a database transaction.
- **Flat allocation.** The root declares a single allocation directory and admits
  an `output_namespace` only as its immediate child, so every key shares one
  depth, no prefix relation between two keys is possible, distinct keys are
  disjoint by construction, and `O_EXCL` creation of a claim file at the exact
  key is a complete realization. This is the cheap path that keeps a manual
  workspace conforming.

A root whose importable legacy outputs do not fit the flat grid declares the
registry discipline or evicts them. Under either discipline the operation must be
atomic with respect to concurrent claimants and durable before `ready` is
recorded.

## Release, tombstones, and reuse

Release a claim only when the run has reached a terminal state, every published
and uncovered artifact in the namespace has been removed or quarantined under
verification, and its owner explicitly releases it — or when an authorized owner
reassigns it. Never infer expiry from inactivity.

Cancellation never leaves published or uncovered artifacts under a released
claim. Immediate release is available only when nothing was ever produced —
cancellation from `planned`, or from `ready` or `running` before any publication.
Otherwise the claim converts, in the same atomic transition that retires the
fencing token, to a **tombstone**: a terminal claim that keeps the namespace
bound to the cancelled `run_id`, unclaimable by any new run, with its artifacts
still attributed to the cancelled manifest. A later run can then neither mistake
stale products for current outputs nor overwrite artifacts the cancelled manifest
still references.

Resuming the same `run_id` retains its claim. Re-running or forking creates a new
`run_id` and a new namespace and records `parent_run_id`; equality of scientific
inputs — even an identical `scientific_design_hash` — does not permit namespace
sharing. Read-only input caches must sit outside run output namespaces and appear
as inputs; mutable shared caches are shared resources and are claimed as such.

**Known limitation.** Tombstone release requires a record no transition permits:
release is allowed only after artifact disposition is verified and recorded in
the cancelled run's final state, but `cancelled` is terminal and no legal
transition writes that record. An implementation must therefore either mutate
terminal state, which the lifecycle forbids, or retain cleaned tombstones
indefinitely, which permanently blocks reuse of a namespace that is in fact
empty. The general claim-release path for a succeeded run carries the same
omission.
