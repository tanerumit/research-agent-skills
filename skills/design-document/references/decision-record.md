# Decision records

An ADR preserves a consequential choice: context, alternatives, decision, and observable consequences. Apply the placement and revision rules in `../SKILL.md`. Follow the repository's ADR format and index.

## Reuse before creating

First determine whether the reader needs current instructions or a consequential choice's historical rationale. Routine rule or implementation revisions update the owning current reference; they do not automatically earn another ADR. An acceptance date establishes a past decision, not present runtime adoption.

Read the decision index or search existing record titles and summaries for the same subject. Revise an existing maintained record for refinements to that decision; do not create version-suffixed siblings for routine iterations. Create a new record for a distinct decision, a genuine reversal, or a successor required by a frozen lifecycle. Link superseded and superseding records.

Keep related choices together when they form one decision a reader must assess; split only when the decisions have distinct readers, lifecycles, or contracts. Do not automatically consolidate an existing cluster while authoring an ADR.

## Content and identity

Use a title that states the choice, such as “Use DuckDB for station joins.” Preserve established filenames and identifiers. Where local conventions use numbered records, allocate the next unused number and never reuse retired ones. Use `project-system` placement defaults only where local policy is absent.

Record status, date, decider/authority when known, material revisions, and supersession links as applicable. A proposed choice is not accepted until the governing authority accepts it. For retained history, link to the current topic owner and state any limits on adoption. Current requirements must be discoverable without reconstructing the decision series.

Include:

- **Context:** forces, constraints, evidence, prior decisions, and consequences of leaving the issue unresolved. Explain why the choice was consequential.
- **Decision:** name the selected option and any precise conditions under which it applies. Mark unresolved or proposed parts explicitly.
- **Alternatives:** credible options, reasons against them, and circumstances in which they would be preferable. Explain when constraints eliminate a meaningful alternative.
- **Consequences and validation:** observable benefits, costs, obligations, migration, risks, and evidence that would confirm or overturn expectations. Distinguish forecasts from measured results.
- **Related contracts:** necessary method/system specifications, dependent ADRs, supersession records, and supporting sources.

For moves or renamed interfaces, describe an atomic migration or compatible transition that keeps required consumers usable. Do not treat a file move alone as completion while imports, commands, configs, or documentation still depend on the old location.

## Consolidation when explicitly in scope

Before combining records, inspect live citations and preserve their resolvability. Preserve decision identifiers and statuses; a proposed section cannot acquire approval merely by moving into an accepted record. Where labels collide, qualify them and record an explicit old-to-new mapping instead of silently renumbering.

Use “consolidated into” for relocation and “superseded by” for a changed decision. Retain transitional stubs while live path citations need them. After live citations are updated, retain the mapping in the existing index or consolidation record before removing stubs within authorized scope. Do not rewrite frozen historical evidence to disguise the move.

Preserve heavily cited section addresses or update their callers with a precise mapping. Inspect replacements for punctuation and anchor damage. Keep the anchor record concise without discarding normative decisions, rationale needed to understand them, or the status/history that qualifies them.

## Completion check

Check that the choice is unambiguous, consequences are observable, evidence and assumptions are distinguishable, identifiers and links resolve, and the record's status reflects actual authority. Keep the decision and rationale brief while preserving necessary contract detail; length alone does not justify companions.
