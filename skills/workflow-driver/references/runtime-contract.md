# Runtime-neutral workflow contract

Read this before driving any run. It defines *what* a workflow run requires from
a runtime; the two adapter references define *how* each runtime satisfies it.
Neither Claude Code nor Codex is the canonical source — both project this
contract.

## The contract

A workflow run is a directed sequence of **stages** with declared dependencies,
executed by **role-owned agents**, punctuated by **human gates**, over **durable
file-backed state**.

| Element | Neutral requirement |
|---|---|
| **Stages & dependencies** | Ordered stages with `conditional_on` predicates (e.g. `branch_decisions.research == fires`); a stage runs only when its predicate holds and its input artifacts exist. |
| **Prompts & artifacts** | Each stage consumes named input artifacts and emits named output artifacts at declared paths; schema-routed artifacts are instantiated from templates and validated in-loop. |
| **Human gates** | Named pause points that are *stage exits*, not stages. The run halts, surfaces the decision, and resumes only on an explicit user answer. Gates may be **conditional** — they fire only when an upstream branch fired (see *Conditional gates*). |
| **Validation & retry** | A stage's output is validated against its schema; a schema error bounces back to the **same** agent once (one self-correction), then escalates. Audit is a two-cycle loop; a cycle-2 non-pass stops the run and triggers the escalation ruling. |
| **Continuation semantics** | On a `revise` verdict the *same* builder agent is continued with findings only, context intact; cycle-2 audit continues the cycle-1 auditor. Fresh re-dispatch is a **logged fallback**, not the default. |
| **Durable run state** | Stage completion (`[done]`) and on-disk artifacts are authoritative. Resume recomputes the position from state, never from memory. Nothing is staged or committed before the commit gate. |
| **Permissions & isolation** | A stage may declare a required isolation (e.g. read-only). The isolation is **enforced by a runtime mechanism** (sandbox / allowlist / hook), not by prompt text. If the mechanism cannot be enforced, the run **fails closed or pauses for approval**. |
| **Failure behavior** | Heavy dispatch stalls are recovered by inspecting partial on-disk work and continuing with a salvage step; fetch is chunked per source so one failure re-runs only its chunk. |

## Conditional gates

Gate *presence* is a function of the run's ratified `branch_decisions:`, not a
fixed list — a gate may be **conditional**, firing only when an upstream branch
fired. When that branch is skipped, its gates do not appear. State a run's gates
by reading its ratified branch decisions, not by workflow name. Repository
profiles may supply concrete gate lists, but do not change this rule.

## Capability model

Ten capabilities the contract needs from a runtime. Each adapter declares
**supported / emulated / unavailable** and, where not natively supported, the
**fallback**. This is the mechanism that keeps runtime differences explicit
instead of hidden.

| Capability | Neutral meaning |
|---|---|
| `spawn` | start a stage agent with a role identity and capability tier |
| `continue` / `resume` | recover the run position after an interruption (run-level) |
| `message` | send a follow-up to the *same* agent thread, context intact (agent-level continuation) |
| `wait` | block on an agent's completion; barrier across parallel agents |
| `stop` | terminate a stage / run |
| `human_gate` | pause and obtain a user decision before proceeding |
| `model_selection` | assign a capability tier per stage |
| `permissions` | enforce declared isolation (read-only vs. write) via a runtime mechanism |
| `session_persistence` | agent context survives across follow-ups within a run |
| `structured_output` | return a schema-validated object from an agent |

## Capability matrix

Codex has **two distinct execution modes** that differ on the load-bearing
capabilities, so they get separate columns. ✅ supported · 🟡 emulated ·
⚠️ conditional / advisory · ❌ unavailable (fallback stated).

| Capability | Claude Code | Codex — in-process subagent | Codex — headless `codex exec` |
|---|---|---|---|
| `spawn` | ✅ `Agent(subagent_type, model, …)` | ✅ named subagent spawn (profile from generated TOML) | ✅ `codex exec` (fresh OS process) |
| `continue`/`resume` (run) | ✅ file-backed `status` | ✅ file-backed `status` | ✅ file-backed `status` |
| `message` (agent) | ✅ `SendMessage`, context intact | ✅ follow-up in same subagent thread | ❌ ephemeral → **fallback: fresh dispatch re-primed from the brief + file-backed context; logged** |
| `wait` | ✅ tool return / `parallel` barrier | ✅ thread completion | ✅ process exit |
| `stop` | ✅ end run / stage | ✅ end run / stage | ✅ process kill |
| `human_gate` | ✅ `AskUserQuestion` | 🟡 explicit pause-and-ask (no structured picker) | 🟡 driver-side pause-and-ask (agent is headless) |
| `model_selection` | ✅ enforced per call (`model` param) | 🟡 **advisory**: tier baked in agent TOML, no per-call override → **fallback: log intended tier if it differs; do not fake an override** | 🟡 advisory: agent default / CLI |
| `permissions` | ✅ allowlist + hooks | 🟡 `sandbox_mode` + `approval_policy` + hooks | ⚠️ `--sandbox` **advisory on Windows** (helper may be missing) → **preflight fails closed / pauses** |
| `session_persistence` | ✅ in-session thread | ✅ in-session thread | ❌ none → durable state is file-backed only; drives the `message` fallback |
| `structured_output` | ✅ `schema` option (StructuredOutput tool) | 🟡 schema-by-scaffold: template + validate-in-loop bounce | 🟡 `-o` final message + external validate |

**The whole portability story is three rows.** `model_selection` (enforced vs.
advisory), `session_persistence` (in-process vs. ephemeral, which forces the
`message` fallback), and `permissions` (enforced vs. advisory-on-Windows, which
forces the fail-closed preflight) are the only capabilities that diverge.
Everything else is uniformly supported. When a divergent capability is not
natively supported, take the stated fallback and **log it** — a silent fallback
is a spec violation.
