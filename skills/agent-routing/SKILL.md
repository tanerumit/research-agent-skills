---
name: agent-routing
description: >
  Use when routing substantial specialist work, dispatching a persona or
  subagent, comparing which agent should handle a task (advisory only), planning
  authorized multi-agent execution, or applying an AGENTS.md subagent gate.
  Invoke when the user types `/agent-routing`. Not for choosing skills, maintaining the role pool
  (`agent-system`, `role-design`), or driving file-backed workflow stages
  (`workflow-driver`).
theme: agents
version: v0.11.0
---
# Agent Routing

## Scope

Apply the host's subagent gate, select a live registered role and supported runtime allocation, dispatch authorized work, and reconcile its result. Host instructions and workflow specifications retain authority over eligibility, stages, pins, approvals, and side effects.

`design-exploration` uses this contract to dispatch an independent reviewer. `workflow-driver` uses its allocation plan while retaining run control.

## Non-Goals

- Apply host skill triggers and read applicable skill files; this skill selects agent personas. Use `agent-system` or `role-design` for role inventory, role design, and activation wiring.
- Let `workflow-driver` own file-backed run state, stage order, and gates.
- Answer advisory role-choice questions without dispatching.
- Use `task-brief` when an assignment needs a structured brief; a brief itself grants no dispatch authority.

## Operating Rules

1. **Resolve authority before eligibility.** Follow explicit user intent and applicable host instructions, then fixed workflow requirements. An advisory question authorizes a recommendation only. Dispatch within the host's stated worker allowance, or one agent when the host states none. Workers beyond it, including two with the same role, require explicit multi-agent authority. A read-only allowance covers only workers whose handoff forbids writes and side effects. Planning cannot create that authority. When asking the owner for that authority, put this line on its own in the message, so the usage report can count how often the gate interrupts: `multi-agent approval requested: <n> workers, <w> writing`. A host-required entry plan names roles, responsibilities, model/effort and dependencies, or recommends inline work; its approval covers dispatch.
2. **Apply the host gate to each proposed worker.** Dispatch only a substantial, separable unit that squarely matches a live registered role and benefits from specialist context. Handle quick read-only lookups, small edits, context-dependent follow-ups, and unmatched work inline. Judge workload and separability rather than the verb in the request. A generic runtime surface can execute a selected role only when its full contract is available; it is not an escape for a failed role match.
3. **Preserve the full request.** Route the best-fit facet and complete any uncovered facet inline after return. In authorized multi-agent work, gate each subtask, sequence dependencies and overlapping writes, and parallelize only disjoint or read-only work.
4. **Plan when the host requires it.** Before workers in a declared multi-stage workflow or substantive authorized multi-agent task, load `references/frontier-planning.md`; it governs planner choice and resume. When authorized workers research one question in parallel, also load `references/research-fan-out.md`.
5. **Select capability economically for every dispatch.** Use only model and effort choices that user/host rules authorize and the live runtime supports, honoring role pins and explicit user choices. Classify the work, resolve that class for the worker's provider through the host's resolver when it has one, and choose an effort within the class's allowed range for the task at hand. Where the resolver also reports the provider's usage windows, follow its advice inside that range: take the lower allowed effort, prefer the provider it names as having headroom, or offer to wait for a reset. The windows never lower judgment work's effort without the owner's say. State the model and effort in the plan or dispatch announcement, and that the budget moved the choice when it did, so the owner can revise them. Give bounded routine execution a lighter allocation; keep adequate reasoning for unresolved methodological or consequential decisions. If a required allocation conflicts with a pin or runtime limit, report it and hold dependent work. Escalate on evidence of a reasoning gap, not on task length or file count; diagnose missing data or broken tools first, and do not treat a model change as resetting the host's retry limits. Claim no unmeasured savings.
6. **Choose context deliberately.** Use a fresh fork with a compact sufficient handoff for separable work; use inherited history when it materially helps and the runtime permits it. If history mode blocks a required model or effort override, choose a supported mode that preserves the task contract. Load `references/runtime-and-handoff.md` when runtime context or override behavior is uncertain, or when using generic spawn or continuation.
7. **Bound the handoff.** Whatever the context mode, the packet states the objective, targets, authorized scope with an explicit read-only or write and side-effect boundary, relevant decisions, exact source paths or short excerpts, method and quality constraints, deliverable, and acceptance checks. It tells the worker to report blockers before broadening scope and not to spawn further agents. For escalation, add attempted approaches, validation results, and ruled-out causes. Omit unrelated history and catalogs; give the live role catalog only to a worker whose job selects roles. Request a compact return of changes or findings, evidence, checks, limits, and blockers, with enough detail to substantiate consequential claims. Deliver the packet in the launch message unless it is too long for the launch surface or must be reread across turns; then put it in the task's existing record or the owning board item's scratch. Resolve its canonical folder, including any worktree link, and give the worker that exact scratch path for the brief, checks and return. If the worker lacks write access, obtain scoped access or keep the packet and return in the conversation. Use the checkout's `.tmp/job/` only for work without a board item. The author deletes a scratch packet when reconciling the return. Include this instruction in the handoff:

   > Before the first edit, read each applicable SKILL.md body completely. Use consecutive bounded reads when output is truncated; selecting headings or initial lines does not complete the read. For each applicable skill, identify its linked-reference load conditions and the task phases they govern. Before each governed action, including verification, read the references whose conditions apply and follow any further triggered links. Keep unrelated references unloaded. Report any governing body or triggered reference that remains incomplete.

   When a read-only worker may run code, name the interpreter and include this one too. A ban on writes alone does not hold, because a script can still claim a session or start a whole test suite. The scratch copy does not make it a writing worker under Rule 1.

   > Read the real checkout in place, but run code only in an exported copy: `git archive <commit>` unpacked into a new folder in your scratch, plus any uncommitted file under review. This covers tests, repository scripts and their `--help`. Run `git init` in the copy before anything else, because Git in a copy that lies inside a checkout otherwise finds the real repository; commit the files there when a check reads tracked files or history. Make the copy the working folder and call the named interpreter by its full path. Point every environment variable that names a real checkout, vault or home folder into your scratch, because an installed command otherwise still acts on the real one. A linked worktree is no substitute, because it shares the repository's branches and session claims. Report a check that needs the live checkout instead of running it.

8. **Reuse and reconcile.** Continue a suitable worker for related authorized work; a continuation grants no new scope. Start fresh when independence matters. Verify material claims in the return. On failure, sharpen and retry within host limits, handle inline, or report the blocker.

## Workflow

1. Classify the request as advisory, inline, single-worker, or explicitly multi-agent; apply the host gate and choose the best live role.
2. Choose the launch surface. With `HC_TERMINAL_ID` set (Herdr App), load `references/herdr-dispatch.md` before any dispatch; it governs the launch surface, forbids falling back to internal subagents, and states the one exception. Otherwise use the native delegation surface.
3. Check runtime role/context/model capabilities; Rules 4 and 6 name the conditional references.
4. Announce `→ routing to <canonical-role>: <why>` and dispatch with the Rule 7 handoff, using the live catalog's exact identifier. Label with the canonical kebab-case role slug, or `<role> [degraded: generic]: <task>` for a generic implementation. A terminal or worker name is a tracking label, not role activation: use a role label only when the runtime loads that role or the worker is told to read its full canonical contract and apply its bound skills, and report instructed loading as distinct from verified loading. When no registered role fits, handle the work inline and report `inline (no suitable specialist)`.
5. Integrate the result with the original request and report verified work, remaining limits, and any inline completion.

## Verification

- Before dispatch, check authorization, role match, worker count (a planner counts as an agent), workflow gates, and write ownership.
- Report requested versus observed effective model/effort and context mode, marking unknowns.
- Walk `references/routing-tests.md` after changing the gate or dispatch rules. Static consistency does not establish fresh-session behavior; behavioral review belongs to `skill-maintenance`.

## Output

State inline, advisory, or dispatched mode; for a dispatch, name the role, scope, allocation, verified result, and any degraded capability or blocker.

## References

Each is loaded at the rule or step that names it: `frontier-planning.md` and `research-fan-out.md` (Rule 4), `runtime-and-handoff.md` (Rule 6), `herdr-dispatch.md` (Workflow step 2), and `routing-tests.md` (Verification), all under `references/`.
