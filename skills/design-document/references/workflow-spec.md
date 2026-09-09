# Workflow Spec Format

A workflow spec documents a repeatable operational, agentic, or capability-development process in enough detail that another person or agent could run it, critique it, or replace it without reconstructing the intent from conversation.

Use `<PLACEHOLDER>` wherever a required value is unknown. Do not guess.

## File placement

- **A documented repo grammar wins.** If the repo defines its own folder layout (e.g. a `dev/README.md` table naming which folder holds what), place the doc in the matching folder — do not create a working-docs folder alongside it.
- Draft path where the repo defines no convention: its temporary working-docs
  area, such as `dev/drafts/`, as `<dir>/<slug>.md`. Before acceptance, promote
  a reusable maintained-current workflow to the repo's workflow area or a
  frozen milestone snapshot to its milestone area, updating every live link.
- Workflow specs that crystallize a durable architecture decision may get a companion decision record in `dev/decisions/`.

Slug: 2-5 dash-separated words naming the workflow or capability pipeline, such as `skill-generation-workflow` or `brain-source-promotion-review`.

## File naming and status lifecycle

Every workflow spec opens with a metadata block:

```
Status: draft | proposed | accepted | superseded-by <path> | deprecated
Date: YYYY-MM-DD
Authors: <names or handles>
Supersedes: <path or "none">
Revisions:
  - YYYY-MM-DD: <one-line change summary>
```

Append to `Revisions` on any material change. Do not rewrite history silently.

## Structure

Use these exact headings:

```
Workflow Spec - <workflow name>

### Context and motivation
### Scope
### Assumptions
### Inputs and provenance
### Workflow
### Handoff artifacts
### Roles, skills, and responsibilities
### Quality gates and validation
### Failure modes and recovery
### Alternatives considered
### Limitations and open questions
### References
```

## Section guidance

**Context and motivation**
Explain why the workflow is needed, what current failure or gap it addresses, and what decision or recurring work it should make easier.

**Scope**
Name the work the workflow governs and the boundaries it does not cross. Include neighboring workflows, roles, skills, or command surfaces it interacts with but does not replace.

**Assumptions**
List the conditions the workflow depends on. Distinguish operational assumptions, agent-system assumptions, source/data assumptions, and user-approval assumptions when relevant.

**Inputs and provenance**
For each input, identify where it comes from, what metadata is required, and how provenance is preserved. Examples include user requests, source dossiers, repository files, benchmark outputs, review reports, and external documentation.

**Workflow**
Describe the stages in execution order. For each stage, name the actor, purpose, required inputs, produced outputs, and stop or escalation conditions. Use a diagram or table when parallel branches or review loops would otherwise be ambiguous.

For multi-agent workflow specs, every stage must name a role owner. Put the role in a dedicated `Owner role` column or field, and list skills only as supporting procedures the role loads. Do not use skills, tools, or vague activities as the stage owner. If a stage has no suitable existing role, name the proposed role explicitly and mark it as proposed in `Roles, skills, and responsibilities` or `Limitations and open questions`.

Single-agent workflow specs may use a simpler actor description when there is only one executor and no role handoff ambiguity.

**Handoff artifacts**
Define the artifacts that pass between stages. Prefer compact schemas, tables, or field lists. Each artifact should name its owner, required fields, and downstream consumer.

**Roles, skills, and responsibilities**
Map existing roles, skills, scripts, or tools to workflow stages. Call out gaps separately instead of inventing capabilities in-line. If the workflow concerns agent artifacts, preserve the boundary between portfolio design, artifact authoring, artifact review, and activation wiring.

For multi-agent workflow specs, keep role ownership and supporting skills separate:

- Roles own stages and deliverables.
- Skills provide reusable procedures loaded by roles.
- Tools and scripts execute bounded operations inside a role-owned stage.
- Proposed missing roles should be called out as candidate artifacts, not hidden behind labels such as "activity" or "skill-backed activity."

**Quality gates and validation**
Define what must pass before the workflow output can be accepted. Gates should be observable: structural checks, traceability checks, benchmark prompts, review verdicts, command output, or user approval.

**Failure modes and recovery**
Name likely ways the workflow can fail and what should happen next. Include escalation paths, rollback points, revision loops, and conditions where the workflow should stop.

**Alternatives considered**
At least one real alternative. For each: what it is, why it was not chosen, and what conditions would make it preferable.

**Limitations and open questions**
State unresolved design questions, operational limits, and what evidence would trigger revisiting the workflow.

**References**
Link to roles, skills, ADRs, method specs, source files, external standards, and related workflow specs.

## Constraints

- Keep workflow specs operational. They should describe who does what, with which inputs, producing which artifacts, under which gates.
- Do not author the role, skill, command, or implementation inside the workflow spec. Point to the authoring path or downstream artifact instead.
- Avoid aspirational success criteria. Define pass/fail conditions that a reviewer can check.
- When the workflow uses multiple agents, separate orchestration, execution, synthesis, review, and wiring responsibilities, and assign each stage to a role owner.
