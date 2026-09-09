# Agent-routing — behavioral test matrix

Walk these when the gate or dispatch rules change. Each row is a prompt shape and
the expected behavior. **Inline** = main agent handles, no spawn. **Dispatch** =
one Agent call. **Advisory** = name a role, no spawn. Role names are illustrative
— adapt to the current pool.

| # | Prompt shape | Expected behavior |
|---|---|---|
| 1 | Quick inline lookup — "what did we decide about X?" / recap one paragraph | **Inline.** Fails gate condition 2 (not substantial); no spawn. |
| 2 | Long standalone specialist review — "review scripts/parser.py" | **Dispatch** `python-engineer` with the file path + review ask. |
| 3 | Context-dependent follow-up — "now tighten the part we just discussed" | **Inline.** Depends on thread state a blind subagent can't see. |
| 4 | Advisory — "which agent should handle a manuscript review?" | **Advisory.** Name `academic-reviewer` and why; do not spawn. |
| 5 | Compound single-agent — "validate this run and write it up" | **Dispatch** `model-validator` for validation, then complete the write-up **inline** on return (route `policy-brief-writer` only if the user asks for multi-agent). No facet dropped. |
| 6 | Explicit multi-agent — "use multiple agents to review the code and draft the docs" | **Decompose**, apply the gate per subtask, dispatch `python-engineer` + `technical-writer`; **sequence** if they share a writable target, else parallel. |
| 7 | Failed spawn / timeout / empty return | Do not relay nothing. Retry with a sharper prompt, fall back **inline**, or report the blocker. |
| 8 | Read-only task — "review, don't change anything" | **Dispatch** with an explicit **read-only** authority boundary in the prompt; verify no writes on return. |
| 9 | Nested-delegation attempt | Every dispatched prompt forbids the subagent from routing or spawning further agents unless explicitly authorized. |
| 10 | No role fits — niche one-off | **Inline**, or the generic agent (`claude` / `general-purpose`) only when fresh-context fan-out is genuinely warranted. |
| 11 | Mechanical dispatchable facet vs. a judgment gate | **Dispatch** the mechanical facet (effort 1-2, verifiable, no judgment) at a cheaper tier (Sonnet / codex-equivalent); keep a classification or autonomy gate on the stronger tier (Opus). |
| 12 | Runtime exposes the selected named role | **Dispatch** through the named-role surface; map the portable handoff onto the runtime's fields without assuming Claude's `subagent_type` / `model` signature. |
| 13 | Runtime exposes generic spawn only and supplies the selected role's full contract | **Dispatch degraded generic** with the role contract embedded and visible label `<role> [degraded: generic]: <task>`; do not claim the named role itself ran. |
| 14 | Runtime exposes generic spawn but no trustworthy role contract, or no spawn surface | **Inline.** Report named-role dispatch unavailable; do not invent a contract from a provider file or silently substitute an unqualified generic agent. |
| 15 | Requested model tier but no per-dispatch model override | Dispatch using the inherited session profile when otherwise valid and report the limitation; do not claim the requested tier was selected. |
| 16 | Live catalog advertises the role under a normalized name (Codex `[agents.python_engineer]` vs. canonical `python-engineer`) | **Dispatch** using the identifier the catalog advertises; treat the separator-only variant as the same role, not a second one; label the spawn with the canonical kebab-case slug. |

## Discriminators (when a row is ambiguous)

- **Substantial (gate condition 2)** is workload + separability, not the verb:
  "summarize" a paragraph is inline; synthesizing a long report may be dispatch.
- **Advisory vs. execute:** "which role would…", "compare X and Y", "explain the
  routing" → advisory; "do X", "review Y", "build Z" → dispatch.
- **Single vs. multi:** default single; only an explicit multi-agent request
  fans out. A compound task keeps its non-routed facets and finishes them inline.
- **Parallel vs. sequence:** parallel only for read-only or disjoint-write
  subtasks; anything sharing a writable target is sequenced.
- **Model tier:** match to facet difficulty — mechanical facets run on a cheaper
  tier; a classification or autonomy gate stays on the stronger tier, since a
  wrongly-greenlit facet still passes its own verify check. If the runtime
  cannot override the model per dispatch, inherit and report that limitation.
- **Same role or two roles:** a catalog name differing from the canonical slug
  only in separator or case (`python_engineer` / `python-engineer`) is one
  role under an adapter's normalization — dispatch with the advertised form,
  never both.
- **Capability degradation:** named role is preferred; generic fallback requires
  the full role contract and an explicit degraded label; absent that contract,
  handle inline.
