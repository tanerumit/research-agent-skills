# Audit Checklist

Load this reference for every audit and before completing a material refactor or
document split.

Record evidence for each applicable check. Mark an item unverified rather than
assuming it passes.

## Classification

- [ ] Identify the primary reader and the one current question the document
      answers.
- [ ] Assign one lifecycle policy: `maintained-current`, `append-only`,
      `frozen-with-supersession`, or `temporary`.
- [ ] Confirm the artifact belongs to `project-reference-docs`; route README,
      tutorial, rationale, agent-instruction, API-reference, task, placement, and
      formatting concerns to their owners.
- [ ] Split content governed by different lifecycle policies.

## Load-unit boundary and budget

- [ ] Confirm every section serves the primary reader question.
- [ ] Identify sections useful independently or maintained on a different
      cadence.
- [ ] Record the load-budget measurement, limit, selection evidence, and current
      measured size.
- [ ] Treat a budget breach as a structural review, not an invitation to cram
      prose.
- [ ] Split by reader question when unrelated material is driving size.

## Canonical-source mapping

- [ ] Map volatile claims to code, tests, schemas, configuration, generated
      output, or a declared prose authority.
- [ ] Confirm the document is canonical only for semantics without a stronger
      source.
- [ ] Remove copied inventories and contract detail that stronger sources
      already pin.
- [ ] Identify every claim whose authority is missing, ambiguous, or
      contradictory.
- [ ] Resolve symlinks or equivalent indirection before concluding that a source
      or reference is absent.

## Current-state integrity

- [ ] State the current model, convention, architecture, or operation as one
      coherent account.
- [ ] Replace superseded passages rather than adding amendments.
- [ ] Remove dated updates, review-round narrative, and parallel old/new
      descriptions.
- [ ] Keep a historical fact only when it changes the current action; phrase it
      as a present constraint.
- [ ] Route rationale and alternatives to `design-document`.
- [ ] Route API contracts, guided procedures, task assignments, and agent rules
      to their respective owners.

## History and archaeology

- [ ] Classify each retained historical block by evidence type.
- [ ] Give durable evidence an explicit destination under the repository's
      existing grammar.
- [ ] Avoid inventing an archive location during cleanup.
- [ ] Preserve material historical artifacts when authority to delete them was
      not granted.
- [ ] Mark obsolete accepted artifacts `frozen-with-supersession` and identify
      their successor.
- [ ] Distinguish recovered fact, inference, and unresolved uncertainty.

## Forward staleness check

Check from document to authority:

- [ ] Resolve every local link, referenced artifact, and explicit heading anchor.
- [ ] Verify named components, modules, states, configuration fields, and
      commands against their current authorities.
- [ ] Execute documented commands when safe, authorized, and proportionate.
      Record commands left unexecuted and why.
- [ ] Confirm examples and lookup tables still describe supported behavior.
- [ ] Confirm links to frozen records and historical evidence still resolve.

## Reverse staleness check

Check from authority back to document:

- [ ] Inventory the current components, schemas, command surfaces,
      configuration sources, and tests relevant to the reader question.
- [ ] Identify new or renamed elements that the document omits.
- [ ] Identify removed elements that the document still presents as current.
- [ ] Inspect relevant source changes since the document was last materially
      verified when version history is available.
- [ ] Check whether generated or auto-loaded configuration changes the behavior
      the prose describes.
- [ ] Confirm the document's declared boundary remains valid as the repository
      has grown.

## Split and navigation safety

- [ ] Inventory headings, stable anchors, and inbound references before moving
      content.
- [ ] Give each resulting document one reader question, lifecycle policy, and
      load budget.
- [ ] Preserve supported stable anchors or update every known inbound link.
- [ ] Publish an old-to-new heading map at the former entry point or canonical
      index.
- [ ] Verify both direct links and links that target headings.
- [ ] Remove obsolete prose after navigation continuity is established.

## Closeout report

Report:

- artifact genre, lifecycle policy, reader, and question;
- load budget and measured size;
- canonical-source coverage and verification gaps;
- content replaced, relocated, frozen, or removed;
- archaeology destinations;
- forward-check evidence;
- reverse-check evidence;
- anchor and inbound-link results; and
- unresolved placement, authority, or deletion decisions.
