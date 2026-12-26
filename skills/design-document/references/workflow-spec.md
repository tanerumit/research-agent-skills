# Workflow specifications

Document an operational, agentic, or capability-development process so another person can run or assess it without reconstructing intent from conversation. Use the common design contract and placement rules in `../SKILL.md`; this reference adds workflow-specific content.

## Choose machinery from the operating need

Describe the work before choosing its execution architecture. Consider recurrence, number of concurrent instances, consequence of error, recovery and resume needs, available observability, and existing tools. Compare the smallest sufficient procedure with an existing script or runner before proposing a new engine.

File-detectable completion can support a useful check; it does not by itself justify schemas, run folders, a driver, or new commands. Conversely, long-lived work driven by external events may need automation if concurrency and recovery make manual state unreliable. Justify each added component through a concrete consumer, failure mode, or recurring operational need. State what cannot be observed automatically and how that limitation affects trust in reported state.

## Required workflow content

- **Entry and scope:** initiating events, intended result, prerequisites, operational/data assumptions, and relevant authorization boundaries.
- **Execution:** order, branches, actor for each activity, inputs, transformation, outputs, stop conditions, and dependencies. A short linear procedure needs no stage table; use a table or diagram when handoffs or branches need disambiguation.
- **Handoffs and state:** what crosses each boundary, who produces and consumes it, required information, and where authoritative state resides. Choose prose, fields, or schemas according to the consumer; machine validation needs a precise contract, while a human handoff may need only a checklist.
- **Validation and decision points:** observable success/failure criteria, applicable existing gates, and which decisions require a person. Distinguish proposed validation, executed evidence, and remaining uncertainty. Acceptance follows the governing policy; a new validating run is not a universal prerequisite for accepting a workflow design.
  For each review, state whether it must pass before its subject is committed or landed.
- **Failure and recovery:** likely failures, partial outputs, retries and their limits, resume/rollback behavior where relevant, and escalation ownership. Explain how duplicate actions and stale state are handled when they matter.
- **Alternatives and limits:** simpler options, operating costs, capability gaps, and evidence that would justify revisiting the architecture.

Link to implementation and existing tools rather than embedding their manuals. Do not create new roles, skills, commands, or workflows inside the specification; identify required capabilities and their downstream authoring owner. A missing capability does not automatically authorize a generation workflow or delegation.

## Additional contract for multi-agent workflows

For actual multi-agent stages, name the owning role and deliverable; supporting skills supply procedures, and tools execute bounded operations. Distinguish orchestration, execution, synthesis, review, and activation authority where those responsibilities exist. Identify missing roles as proposed, not available.

Document reviewer independence when the user or selected review process requires it. `agent-routing` owns role and model allocation; record its applicable decisions or requirements rather than prescribing model tiers here. `workflow-driver` owns execution mechanics for workflows using it. The specification does not grant delegation authority.

## Completion check

Walk one ordinary path and one consequential failure path through the written workflow. Check that inputs have a source, handoffs have a consumer, state has an owner, success is observable, and recovery does not depend on undocumented knowledge. Report missing evidence rather than treating a coherent specification as proof that the workflow works.
