# Decision-record format

A decision record (ADR — Architecture Decision Record) captures a single non-trivial decision: the context that forced it, the options considered, the choice made, and the consequences that follow. Shape follows Michael Nygard's template with light additions for living-document discipline.

Use `<PLACEHOLDER>` wherever a required value is unknown. Do not guess.

## Overlap check — before creating any ADR

Each ADR is the single source of truth for one subject/implementation area. Before creating a new ADR:

1. Read the decision-record index (`dev/decisions/index.md` or equivalent) and scan titles and decision summaries for the subject area of the new decision.
2. If no index exists, grep the ADR directory's filenames and titles.
3. **If an existing ADR covers the same subject area, revise that ADR instead of creating a new one**: update the body, add a `Revisions:` entry, and adjust `Status` if needed. Iterations, tune-ups, and version bumps of an existing design are revisions, not new ADRs.
4. Create a new ADR only when (a) the decision concerns a genuinely new subject area, or (b) it *reverses* an accepted decision and the superseded rationale must stay visible as-is — then use the `superseded-by` / `Supersedes` links.

When in doubt, revise the existing ADR. A cluster of sibling ADRs on one subject (e.g. `-v0.2.0`, `-v0.3.0` suffixes) is the failure mode this check exists to prevent.

## Consolidating siblings into an anchor

When the overlap check catches a cluster that *already* exists — several sibling ADRs on one subject — fold them into a single anchor ADR. This is reference-integrity work, not rewriting: the risk is breaking the citations that point at the folded ADRs. Five moves keep it safe:

1. **Preserve every decision label verbatim.** Fold each sibling's decisions into the anchor keeping their original identifiers (`D1`–`D7`, `X.1`, `§3.4`, `F2`, …) exactly. Code and prose cite decisions by label; a reader resolving `ADR 0013 D2` must find `D2` under the anchor without re-deriving which new section it became. Preserving labels turns every citation update into a mechanical number swap.
2. **Tombstone first — the stub is a transitional safety net, not necessarily permanent.** Reduce each folded file to a stub carrying an explicit **old → new citation map** (`ADR 0013 D1…D7 → ADR 0007 D1…D7`; `ADR 0012 §3.1 → ADR 0007 X.1`; bare `ADR 0013 → ADR 0007 §14.4`). While live citers still point at the old paths, the stub means any citer you miss resolves one hop away, so the swap need not be perfect. **Once every *live* path-citer is repointed** (only frozen/historical run records still name the old path — harmless), you may **delete the stubs and move their citation maps into one consolidation log** (e.g. a "Retired numbers" section of the ADR index) so the retired numbers stop cluttering the ADR list. Keep the number itself retired — never reused — and recorded in that log. Do not delete a stub while a live document still links it by path.
3. **Say "consolidated-into", not "superseded-by".** A consolidation is not a reversal — the decisions still hold, they just moved. Reserve `superseded-by` / `Supersedes` for genuine reversals. Use `Status: consolidated-into <anchor> §N` and add a `Revisions:` entry on the anchor.
4. **Carry each folded decision's status forward.** A `proposed` (unvalidated) decision folded into an `accepted` anchor stays proposed — mark the anchor's status and the folded section so you do not silently ratify unvalidated work. Preserve any "this is a spike, not a commitment" framing.
5. **Keep the surviving anchor's section addresses stable when rewriting it in place.** Section-level citations (`ADR NNNN §5.3`, `§14.2`) are as load-bearing as decision labels and often far more numerous — grep for them *before* restructuring (they accumulate in generated headers, per-artifact changelogs, and machine-spec comments). Keep heavily-cited sections at their existing numbers, and add new content — including a folded sibling's material — as *new* top-level sections rather than renumbering. Preserving addresses turns the citer sweep for the surviving anchor into a no-op; only the folded siblings' citers need repointing.

Keep the anchor compact: summarize each folded ADR by label + one or two lines + a pointer to its run record, rather than pasting the originals verbatim (concatenation is how the anchor balloons past the 1–2 page target). When you then bulk-swap citers, **beware punctuation-adjacent replacement** — a greedy pattern like `§[0-9.()]*` will eat the trailing `)` or `.` in `(ADR 0013 §4)` or `per ADR 0012 §3.4.`; word-diff the swept files to confirm each change is only the reference token.

## File placement

- **A documented repo grammar wins.** If the repo defines its own folder layout (e.g. a `dev/README.md` table naming which folder holds what), use the folder it names for decision records rather than creating a sibling alongside it.
- Default path where the repo defines no convention: `dev/decisions/NNNN-<slug>.md` with a zero-padded four-digit sequence (`0001-`, `0002-`, …). Create it if it does not exist; do not re-route to a different location without confirming.
- Sequence numbers are assigned at the time of creation and never reused, even if a record is later deprecated.

Slug: 2–5 dash-separated words in decision form (`use-duckdb-for-station-joins`, not `duckdb`).

## File naming and status lifecycle

Every ADR opens with a metadata block:

```
Status: proposed | accepted | deprecated | superseded-by <NNNN-slug>
Date: YYYY-MM-DD
Deciders: <names or handles>
Consulted: <optional — stakeholders whose input shaped the decision>
Supersedes: <NNNN-slug or "none">
Revisions:
  - YYYY-MM-DD: <one-line change summary>
```

The title lives in a `## Structure` heading (below). If a repo instead keeps the title *inside* the frontmatter (common in Obsidian vaults so it shows in the Properties panel), it must be a quoted `title:` key — `title: "ADR NNNN — Title"` — never a bare `ADR NNNN — Title` line. A bare line is invalid YAML (the following `Status:` triggers "mapping values are not allowed here") and Obsidian flags the note's properties. Quote the value so titles containing a colon (e.g. `Three-tier source architecture: ...`) still parse.

Status transitions:
- `proposed` → `accepted` when the decision is ratified.
- `accepted` → `deprecated` when the decision is withdrawn without a direct replacement.
- `accepted` → `superseded-by 00NN-slug` when a later ADR *reverses* it. The superseding ADR sets `Supersedes: 00NN-slug`.

An ADR is a living document within its subject area: when the design evolves (refinements, new stages, version bumps), revise the existing ADR in place and record the change in `Revisions:`. Supersede with a new ADR only when the decision is reversed or replaced and the old rationale must remain readable as-is — see **Overlap check** above.

This is a `maintained-current` body with an `append-only` revision log. A
repository may instead freeze a milestone decision record; when it does,
declare `frozen-with-supersession` and create a linked successor rather than
freshening the snapshot. Draft copies are `temporary` and must not remain the
target of durable links after acceptance.

## Structure

Use these exact headings:

```
ADR NNNN — <title in decision form>

### Context
### Decision
### Consequences
### Alternatives considered
### Related
```

## Section guidance

**Context**
The forces at play: technical constraints, business or research pressures, prior decisions, and what would happen if no decision is made. Two to five paragraphs. Write it so a reader joining the project in a year can understand why the decision was not obvious.

**Decision**
A single paragraph, present tense, active voice: "We will do X." Name the chosen option unambiguously. If the decision is conditional ("X for datasets under 10 GB, Y above"), state the condition precisely.

**Consequences**
Name observable, checkable effects. Structure as three buckets:

- *Positive* — capabilities gained, costs avoided, friction reduced
- *Negative* — capabilities constrained, new obligations, debt incurred
- *Neutral* — changes that are neither wins nor losses but must be planned for (migration steps, new dependencies)

Each consequence must be concrete. "Improves performance" is not a consequence; "P95 ingest latency drops below 2 s for the station-join workload" is.

When the decision entails **moving or renaming files or modules**, the migration consequence must confirm each move commit is independently runnable. A pure `git mv` breaks every reference the instant it lands — imports, workflow `script:`/rule paths, `source()`/`include` calls, and config path strings — so plan either an atomic move+reference-rewrite commit (justified as one mechanical transform) or a transitional re-export shim, never a bare move that leaves the tree un-runnable between commits.

**Alternatives considered**
At least one real alternative. For each:
- Name and one-line description
- Why it was not chosen (the specific disqualifying factor, not a general dismissal)
- Under what conditions it would have been preferred

An ADR with no alternatives is an announcement, not a decision.

**Related**
Links to:
- companion method specs, if the decision depends on or enables a specific method
- ADRs this one supersedes or is superseded by
- ADRs this one depends on (e.g., "assumes ADR 0003 — single-region deployment")
- upstream issues, RFCs, or external documents

## Constraints

- Target 1–2 pages. An ADR longer than that is usually two ADRs.
- One decision per ADR. If two decisions are intertwined, split and cross-reference.
- No code unless a short snippet is the clearest way to pin down the contract being decided.
- Write decisions so they can be disagreed with. If every reviewer nods, the *Context* is probably hiding the real trade-off.
