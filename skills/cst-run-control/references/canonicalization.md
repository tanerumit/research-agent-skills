# Canonicalization and digests (`cst-canon/1`)

Load before computing or verifying `config_hash`, `scientific_design_hash`,
`intent_hash`, or any input digest.

Canonicalization is normative and versioned, not a producer convention. Each
`schema_version` fixes exactly one canonicalization, named by
`canonicalization_id` in the intent record so a reader knows which rules apply
before it recomputes anything. For `schema_version` 1 the canonicalization is
`cst-canon/1`. The rules are language-neutral by design: a Python, R, Julia, or
hand-written YAML producer must reach the same bytes.

## `cst-canon/1`

- **Canonical data model.** The JSON data model restricted to objects, arrays,
  strings, integers, booleans, and null. Serialization is RFC 8785 (JSON
  Canonicalization Scheme): UTF-8, no insignificant whitespace, object keys
  ordered by UTF-16 code unit.
- **Numbers.** Binary floating-point values are forbidden in hashed fields.
  Integers serialize as JSON integers; every non-integral quantity is a decimal
  **string** in a fixed, schema-declared precision. This removes float-formatting
  divergence between languages rather than trying to specify it away.
- **Strings.** Unicode NFC-normalized before serialization.
- **Paths and URIs.** Paths are POSIX-separated, relative to a declared root,
  with no `.` or `..` segments and no drive letters or backslashes. URIs are
  RFC 3986-normalized with uppercase percent-encoding. A path is an identifier
  for a location, never an identity for content.
- **Presence.** An absent optional field is an omitted key; explicit `null` is a
  distinct value meaning "known to be absent" and is never used interchangeably.
  Empty arrays and objects are serialized as such.
- **Collections.** Every array is declared either `ordered` (order is semantic;
  `attempts` is the canonical example) or `set` (order is not semantic; `inputs`,
  `shared_resources`, and stage-graph edges are). A `set` array is sorted by its
  schema-declared sort key before serialization.
- **Secrets.** Fields marked `secret` are excluded from every digest and must
  never be written into a manifest at all; credentials appear only as opaque
  reference identifiers.
- **Binding revisions.** A `revision` must be an immutable identifier — a commit
  SHA, a content digest, or an immutable registry digest. A mutable tag, branch
  name, or version range is not a revision and fails validation. Configuration
  includes are content-addressed and inlined by content before hashing.
- **Digest representation.** `sha256:` followed by lowercase hex.

## Which fields enter which digest

Three digests with explicitly disjoint purposes and explicitly stated inputs.

| Digest | Computed over | Explicitly excluded |
| --- | --- | --- |
| `config_hash` | The fully resolved configuration document — defaults expanded, includes inlined by content — canonicalized. Not the source file's bytes. | Comments, formatting, include paths, secrets |
| `scientific_design_hash` | The canonicalized `scientific_design` subtree (perturbation domain, realization design, indicator and threshold definitions, acceptance references, overlay specification, `stage_graph`), plus `config_hash`, plus the science-bearing `capability_bindings` with revisions (`decision_framing`, `data_adapter`, `ensemble_generator`, `simulation_engine`, `impact_model`, `performance_analysis`, `robustness_evaluation`, `projection_overlay`), plus the typed `inputs` with their roles and hashes | `run_id`, `created_at`, `parent_run_id`, `owner_id`, `conformance`, `output_namespace`, `resource_request`, `resume_policy`, and the `orchestrator` binding |
| `intent_hash` | The entire canonicalized `run-intent`, including `scientific_design_hash` | `run_id`, `created_at`, and `intent_hash` itself |

`intent_hash` is deliberately not narrowed: it is the identity of the full
execution intent, and it is what `run-state` must match.
`scientific_design_hash` is the separate, stable answer to "are these two runs
the same experiment?" Two runs differing only by owner, namespace, resource
request, resume policy, or orchestrator binding — a manual run, a Snakemake run,
and a future service run of the same experiment — share a
`scientific_design_hash` while having different `intent_hash` values. That makes
reruns groupable and distinguishes a scientific change from an operational
relocation; `parent_run_id` records lineage but is not an equivalence key.

**Known limitation.** `scientific_design_hash` is not a pure
scientific-equivalence key. It ingests the entire resolved configuration through
`config_hash`, and that document commonly carries operational-only fields —
output paths, scheduler profiles, thread counts, logging, staging, runtime
controls — which re-enter the digest even though their duplicated top-level
counterparts and the `orchestrator` binding are excluded. The grouping property
therefore holds only across the fields the table excludes. Where two resolved
configurations disagree outside those fields, reruns fail to group and an
operational relocation is misread as a scientific change.

## Identity

`run_id` is assigned once and never reused, even for identical intent. Each
`schema_version` ships conformance vectors — worked `run-intent` and `run-state`
fixtures with their expected digests. An adopter that cannot reproduce the
vectors is non-conforming and must not exchange manifests. The vectors are the
executable definition of the canonicalization; this prose is its rationale. See
`references/conformance-vectors.md` for the vector format.
