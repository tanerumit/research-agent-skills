# Artifact Router

Load this reference for every invocation of `project-reference-docs`.

## Route by reader question

| Reader question | Artifact owner |
|---|---|
| What is this project, tool, or directory, and what should I do first? | `technical-readme` |
| How do I complete and understand a worked sequence? | `tutorial-authoring` |
| What structure, convention, or recurring operation is current now? | `project-reference-docs` |
| Why was a method, architecture, or workflow chosen, and what alternatives were considered? | `design-document` |
| What must an agent do when working in this repository? | `project-instructions` |
| What are the callable interfaces, fields, parameters, returns, or error contracts? | `api-documenter` |
| What bounded work should an implementing agent perform? | `task-brief` |
| Where should the artifact live? | `project-system` |
| How should Markdown, diagrams, links, or cross-references be expressed? | `markdown-mermaid-writing` |

A current architecture description is in scope when it answers what components,
boundaries, dependencies, or flows exist now. Route the rationale for those
boundaries to `design-document`.

An operational reference is in scope when readers look up current commands,
states, configuration relationships, recovery entry points, or recurring
maintenance facts. Route sequential teaching to `tutorial-authoring`, API
contracts to `api-documenter`, and repository-specific incident procedures to
their declared artifact owner.

## Lifecycle policies

Assign exactly one primary lifecycle policy before editing.

| Policy | Use when | Update behavior | History treatment |
|---|---|---|---|
| `maintained-current` | Readers expect the latest correct answer | Revise in place; replace superseded content | Route evidence about prior states elsewhere |
| `append-only` | Sequence and timing are the evidence | Add new entries; preserve prior entries; append corrections | History is the artifact |
| `frozen-with-supersession` | The artifact must remain evidence of an accepted or published state | Preserve the body; create or designate a successor | Record explicit supersedes/superseded-by relations |
| `temporary` | Material supports unfinished work and has no durable reader contract | Revise freely; promote, close, or discard under repository policy | Do not cite it as durable authority |

Durability and mutability are separate. A `maintained-current` reference is
durable and mutable. An `append-only` log and a
`frozen-with-supersession` record are durable under different update rules.
A `temporary` note may be useful without being durable.

## Classification tests

Use `maintained-current` when all of these are true:

- A reader needs one current answer rather than a chronology.
- The artifact should change when the project changes.
- Superseded prose would mislead a reader if retained alongside the new state.
- The document's value depends on agreement with stronger sources such as code,
  tests, schemas, or configuration.

Use `append-only` when removing an earlier entry would destroy the evidence the
artifact exists to preserve.

Use `frozen-with-supersession` when later correction must not make the earlier
accepted state appear never to have existed.

Use `temporary` when the material is exploratory, task-local, unreviewed, or
awaiting promotion into a durable artifact.

If one file mixes policies, split it. Do not place an append-only changelog or
frozen decision history inside a maintained-current reference merely because
the subjects overlap.

## In-scope current-reference types

- **Maintainer guide** — recurring knowledge needed to inspect, change, test, or
  recover a subsystem.
- **Convention reference** — current naming, schema, layout, data-shape, or
  behavioral conventions that humans consult.
- **Current architecture description** — present components, boundaries,
  dependencies, interfaces, and flows without design-round archaeology.
- **Operational reference** — lookup-oriented commands, states, configuration
  relationships, maintenance entry points, and verification cues.

Each type still needs one primary reader question per load unit. A document
labelled "maintainer guide" is not permission to collect every fact maintainers
might ever need.

## Reciprocal handoff expectations

Before activation, check each adjacent owned skill present in the active
portfolio for a return pointer:

- `project-system` routes current-reference content craft here after it settles
  placement.
- `project-instructions` routes living human-facing references here while
  retaining agent-instruction authority.
- `technical-readme` routes deep current-state lookup material here.
- `tutorial-authoring` routes non-sequential lookup material here.
- `design-document` routes present-state descriptions here when rationale and
  alternatives are not the deliverable.
- `task-brief` routes durable current-reference outcomes here after the bounded
  assignment is complete.

`api-documenter` is a role rather than an owned skill. Treat
`markdown-mermaid-writing` as a formatting dependency; if it is vendored, a
missing reciprocal pointer is expected.
