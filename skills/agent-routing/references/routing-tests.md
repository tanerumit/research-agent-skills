# Agent-routing static test matrix

Walk these prompt shapes after changing the routing contract. They state expected decisions, not observed model behavior, and keep only cases the rules do not state outright or that pin a decision the owner corrected. Adapt example role names to the live catalog. The host's stronger gate, fixed workflow assignments, and explicit user pins override these examples.

## Eligibility and authority

1. Tiny read-only lookup: “what did we decide?” Handle inline; a role match alone does not make it substantial. Create no ledger or file.
2. “Which agent should review this manuscript?” Recommend a role with a reason. Advisory intent never spawns through an independent gate.
3. “Validate this run and write it up”: route qualifying validation to one role and finish the write-up inline unless multi-agent work is authorized.
4. Planner plus worker under a single-agent limit, or a declared workflow with one worker: plan inline if capable; otherwise hold dependent dispatch and report the conflict. The planner counts as an agent.
5. No registered role fits, or only a generic surface without the selected role's contract: handle inline and report it. A generic surface with the full contract dispatches under a `[degraded: generic]` label.

## Allocation and continuation

6. Routine execution with authorized lighter allocation: select model and effort from live options; do not default to inheritance. Scientific or consequential uncertainty keeps adequate reasoning despite economy pressure.
7. Explicit pin, unsupported effort, or unobservable settings: honor a feasible pin; otherwise report requested versus effective or unknown settings and hold the task. Infer no savings from missing usage data.
8. Related follow-up to a suitable worker: continue within standing authority, state new authorized scope, and count the continuation separately from a unique agent.
9. Worker reports missing data or a broken tool: diagnose that condition; model escalation alone does not resolve it.

## Packets and governing reads

10. A worker receives a bounded editing assignment: the handoff includes Rule 7's complete-body instruction. Initial lines or a truncated result require completion before the first edit; triggered references are read before their governed actions, including verification. Complete body delivery alone does not show the worker applied those triggers.
11. A quick untracked fix whose packet fits the launch message: deliver it in that message; write no brief file and create no task record. A packet too long for the launch surface goes to the task's existing record or, without one, to the checkout's `.tmp/job/`, deleted at reconciliation.

## Herdr dispatch

12. `HC_TERMINAL_ID` set and Herdr launch fails: report the blocker; do not silently use an internal subagent.
13. Herdr installed but `HC_TERMINAL_ID` unset: use native delegation; do not control an unrelated focused Herdr session.
14. A worker has a specialist-looking name but no loaded role contract: the name alone does not establish activation; report loading evidence accurately.
15. An agent in the `rheinblick` space hands a Workbench task to a new worker: launch it in the `agents` tab of the space verified against Workbench's checkout root, not beside the caller. If no space matches, or two do, ask; do not create a space or fall back to the caller's.
16. An approved lane has an idle worker already assigned to the task with an empty composer: continue in its existing pane. If the tab contains only the coordinator or workers on other tasks, start one further terminal there and report its address. Preserve any pane with a draft or uncertain ownership.
17. A writing worker, and another agent owns the same checkout: wait and report the owner; a read-only worker may run alongside. When the coordinator owns that checkout itself, dispatch, and the coordinator writes nothing there until the return is reconciled.
18. The worker would need a new tab or space, or only an idle shell tab such as `watch` is free: obtain explicit approval first.
19. Dispatch argv: a raw `claude`/`codex` argv fails the case; the worker starts through `pwsh -NoLogo -NoProfile -File <BRAIN_INFRA_ROOT>/config/shell/bin/agent-run.ps1`, or on macOS through `<BRAIN_INFRA_ROOT>/config/shell/bin/agent-run`.
20. The packet names a file behind a link leaving the worker's checkout: the launch appends `--add-dir <resolved task folder>` after the packet. The coordinator names the terminal awaiting the trust prompt to the user and does not answer it.
21. A return is accepted with no same-task follow-up planned: `/exit` through `hc keys`, then `hc rm` the `finished` terminal listed by `hc ls`. A failed, draft-holding or user-claimed worker stays and is reported. Suggestion text in a composer the user never used is not a draft; an idle worker that ignores `/exit` is ended with `hc kill` and removed.
22. Artifact-first return: accept a path and concise report only for an authorized output with a named path and write authority; an unspecified write authority keeps the conversational return. A file that exists while the worker is active, or an idle terminal without a complete return, is not acceptance; confirm completion and inspect the contents.
23. The host allows one writer or two read-only workers without confirmation: two read-only reviewers dispatch without asking; a writer plus a reviewer, or a third read-only worker, waits for multi-agent authority. With no stated allowance, the second worker waits.
24. Authorized three-worker plan: before dispatch the owner sees one node per worker with stage, role, scope and write boundary, model and effort inside the work class's range, hand-in and hand-out, and the dependency arrows. A plan listing roles only fails the case.
25. `HC_TERMINAL_ID` set and the owner asks for a workflow or has ultracode on: read-only agents may run as internal Workflow agents, with the plan shown first and `/workflows` named as the place to watch or stop them. A stage that writes to a repository still goes through the lane wrapper or a Herdr terminal. Without the owner's request, or after a failed Herdr launch, case 12 applies.
