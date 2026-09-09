---
name: agent-routing
description: >
  Use when the user explicitly asks to route or dispatch a task to the best
  persona/subagent, types `/agent-routing`, asks "which agent should handle
  this" (advisory — recommend without spawning; see Operating Rules), or
  requests a multi-agent execution. Also the canonical procedure the AGENTS.md
  "Subagent routing" gate points to for auto-dispatch. Not for choosing skills
  (the harness loads those by trigger), building or auditing the role pool
  (`brain-agent-system`, `role-design`), or driving skill-gen / role-gen or
  file-backed workflow runs (`workflow-driver`).
theme: agent-system
version: v0.5.1
---
# Agent Routing

## Scope

Match a user request to the best-fit registered persona, dispatch it through the
active runtime's supported subagent surface (auto-dispatching by default), and
integrate the result back into the conversation. This is the canonical procedure
behind the AGENTS.md **Subagent routing** convention: the convention holds the
always-on *gate* (when to route at all); this skill holds the full classify →
dispatch → integrate procedure, the single-vs-multi branch, and the handoff
contract. Authority starts when a task arrives and a persona might fit, and ends
only when the dispatched work has returned and been reconciled with the original
request (or the task was handled inline because the gate said so).

`design-review-loop` applies this procedure at its run start to bind the author
and domain-lens roles its stages dispatch.

## Non-Goals

- Not skill selection — the harness auto-loads skills by their `description`
  triggers; this skill routes *agent personas*, not skills.
- Not role-pool construction, auditing, or manifest wiring — use
  `brain-agent-system`, `role-design`, `role-maintenance`.
- Not skill-gen / role-gen or any file-backed workflow-run orchestration — that
  is `workflow-driver` (either runtime) or the `/skill-gen` / `/role-gen` drivers.
- Not a replacement for the main agent handling ordinary work inline. Routing is
  for substantial, clearly-specialist units of work, not every prompt.
- Do not assume one provider's agent registry or call signature. Classify
  against the live role catalog supplied by the runtime adapter. If no catalog
  is supplied, do not invent role names or infer activation from provider files.

## The routing gate (apply before dispatching)

Dispatch to a subagent **only when both hold**:

1. **Clear match** — the task falls squarely inside one registered role's scope.
   Read the agent-type descriptions already in context; most state "produces X;
   **not** for Y" — use the "not for" clauses to disambiguate. Not every role
   description carries that clause; fall back to its scope sentence.
2. **Substantial fresh-context work** — a self-contained unit that benefits from
   a specialist starting clean. Judge by *workload and separability, not the
   verb*: "review a module", "draft a section", "build a figure", "validate a
   run" qualify; a short recap does not, even when it shares a verb with a heavy
   task (summarize a paragraph vs. synthesize a 40-page report).

Handle **inline** (do not dispatch) when any of these holds, even if a role
loosely matches:

- Quick question, lookup, or recall ("what did we decide?").
- A small edit you are already mid-flow on.
- Conversational follow-up that depends on this thread's context — subagents
  start blind to the conversation and cannot reconstruct it.
- Orchestration you are actively managing turn-by-turn.
- The task's essential context cannot be packaged into a self-contained prompt
  (see the handoff contract) — reconstruct-or-handle-inline beats a blind spawn.

When the gate says inline, say so briefly and proceed inline; do not spawn.

## Operating Rules

- **Single best-fit by default.** Pick the one role whose scope most tightly
  matches. Ties break toward the more specific role (`python-engineer` over a
  generic agent; `academic-reviewer` over `critical-thinker` for a manuscript).
- **Auto-dispatch — do not ask first.** When the gate passes and the user asked
  for the work to be *done*, spawn immediately, stating `→ routing to <role>:
  <why>`.
- **Advisory questions get an answer, not a spawn.** When the user only asks
  which role *would* fit, to compare roles, or to explain the routing — name the
  role and why, and stop. Dispatch only when execution is requested or the
  always-on gate independently selects routing.
- **Preserve the whole request.** A specialist covering one facet does not
  license dropping the rest. When the single best-fit role covers only part of a
  compound task ("validate this run *and* write it up" → `model-validator`
  covers validation, not the brief), route that facet, then **complete the
  remaining facets yourself inline after the subagent returns**. Explicit
  multi-agent permission is only needed to spawn *additional* agents — never a
  precondition for finishing the original scope. If the facets cannot be
  separated cleanly, handle the whole request inline.
- **Multi-role only on explicit multi-agent request.** Fan out to several roles
  *only* when the user explicitly asks for a multi-agent execution — "multi-step"
  alone does not qualify (route it as one role, or apply the preserve-the-whole-
  request rule). On an explicit request, decompose first and apply **the routing
  gate to each subtask independently**.
- **Match the model tier to the facet.** Set the dispatched agent's model to the
  facet's difficulty rather than a fixed default: send mechanical facets (effort
  1-2, verifiable by a documented check, no judgment) to a cheaper tier — Sonnet
  or the codex equivalent — and keep Opus for judgment-heavy facets, reserving
  Fable for a re-raised hard case a strong model has already contested. Keep a
  classification or autonomy gate on the stronger tier: a wrongly-greenlit facet
  still passes its own verify check, so a cheaper gate trades correctness for cost.
- **Map intent to runtime capability.** Use the strongest supported dispatch
  mode without pretending unavailable features exist:
  - **Named-role surface:** dispatch the selected registered role directly.
  - **Generic-only surface:** use a generic subagent only when the runtime
    provides the selected role's full contract; embed that contract and label
    the dispatch `<role> [degraded: generic]: <task>`.
  - **No usable spawn surface or no role contract:** handle inline and report
    that named-role dispatch is unavailable.
  Model selection is also capability-dependent: request the chosen tier only
  when the surface supports a per-dispatch override; otherwise inherit the
  session profile and state that constraint.
- **Dispatch with the runtime's spelling; label with the canonical slug.** Role
  slugs are kebab-case canonically (`python-engineer`), and an adapter may
  normalize them for its own registry — the Codex adapter registers
  `[agents.python_engineer]` for that same role, while Claude and Copilot keep
  the kebab form. Read the identifier off the live catalog and pass it back
  verbatim in the call; a slug remembered from another runtime, or rebuilt by
  hand, names a role that does not exist there. Treat a catalog name that
  differs only in separator or case as the same role, not a second one. In the
  visible label and anywhere the user reads it, use the canonical kebab-case
  slug so labels stay comparable across runtimes.
- **Pass a complete, self-contained handoff.** A subagent cannot see this
  conversation, so its prompt is the entire contract. Include:
  - the objective and the **full** scope assigned to it;
  - concrete targets (file paths, the artifact, identifiers);
  - relevant decisions and source material from this thread;
  - constraints, non-goals, and side-effect authority — name **read-only**
    explicitly when it must not write;
  - the expected deliverable and how to verify it;
  - an instruction to **report blockers rather than broaden scope**, and to
    **not itself route or spawn further agents** unless you authorize it.
  A bare "review the code" with no path, or an unstated authority boundary,
  fails or misfires.
- **Prefix the visible dispatch label with the role name.** Use `<role>: <short
  task>` for named-role dispatch and `<role> [degraded: generic]: <short task>`
  for a generic fallback; use `anon:` only when no registered role is intended.
- **Integrate the return — never blind-relay.** When a subagent returns, inspect
  its result, reconcile it against the original request, and verify material
  completion claims where practical. On a failed spawn, timeout, partial result,
  out-of-scope output, or a request for clarification, either retry with a
  sharper prompt, fall back to handling it inline, or report the blocker — do not
  pass raw output through unchecked.
- **No match → inline or generic.** If no role's scope fits, handle inline, or
  use the generic agent (`claude` / `general-purpose`) only when fresh-context
  fan-out is genuinely warranted.

## Workflow

1. Apply **the routing gate**. If it says inline (or the request is advisory),
   handle it inline and stop.
2. Classify against the agent-type descriptions in context; pick the single
   best-fit role. For an explicit multi-agent request, decompose and re-apply the
   gate to each subtask.
3. Inspect the runtime adapter's capabilities: named roles, generic spawn,
   role-contract access, per-dispatch model override, and writable-isolation
   behavior. Select named-role, degraded generic, or inline mode per Operating
   Rules.
4. Compose the runtime call per the handoff contract. Map the portable fields
   (role, visible label, objective, full scope, targets, thread context,
   authority boundary, deliverable/verification, no-re-delegation instruction,
   requested tier) onto fields the active surface actually supports. Never
   hard-code provider fields such as `subagent_type` or `model` into the
   portable contract.
5. Announce `→ routing to <role>: <why>`; add `[degraded: generic]` when using
   that fallback, then spawn. For multi-agent, sequence
   dependent subtasks; run subtasks in parallel only when they share no writable
   target (read-only or disjoint write ownership) — otherwise sequence them
   (mirror the workflow `pipeline()`/`parallel()` distinction).
6. On return, **integrate** per the rule above: inspect, reconcile, verify, then
   complete inline any facet the routed role did not cover, and relay a faithful
   summary — the subagent's raw output is not shown to the user directly.

## Verification

- Gate applied before any spawn; inline and advisory cases not dispatched.
- Exactly one role dispatched unless the user asked for multi-agent; every
  requested facet is either routed or completed inline (none silently dropped).
- Runtime capabilities were checked before dispatch. Named-role, degraded
  generic, or inline behavior matches the mapping rule; no unavailable
  provider feature was implied.
- Every visible dispatch label is prefixed with its role name; generic fallback
  is explicitly marked `[degraded: generic]` (`anon:` only when no role is intended).
- The dispatched identifier is the one the live catalog advertises, not a slug
  carried over from another runtime; separator-only variants resolve to one role,
  and the visible label uses the canonical kebab-case slug.
- Requested model tier matches the facet's difficulty when the surface permits
  an override; otherwise inherited model selection is reported. Classification
  and autonomy gates stay on the stronger tier where the runtime permits it.
- Each dispatched prompt is self-contained: full scope, targets, authority
  boundary, deliverable, and the no-re-delegation instruction.
- Returns are inspected and reconciled, not blind-relayed; failures and timeouts
  fall back inline or report a blocker.
- Walk `references/routing-tests.md` when changing the gate or dispatch rules.
- Role/manifest changes are out of scope here — hand any pool edits to
  `brain-agent-system`.

## References

- `references/routing-tests.md` — behavioral test matrix (inline vs. dispatch vs.
  advisory, compound single-agent, explicit multi-agent, failed spawn,
  nested-delegation prevention). Walk it after editing the gate or dispatch rules.
