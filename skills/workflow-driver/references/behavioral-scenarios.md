# Behavioral scenarios

Trigger, near-miss, and mechanic scenarios for the workflow-driver skill.
Evidence states are deliberately narrow:

- **observed** — the exact behavior ran live and has a dated durable record;
- **partial** — a nearby mechanism ran, but the exact variant remains untested;
- **pending** — no durable live evidence yet.

Update a row only when its evidence pointer names a durable record. A passing
unit test of prose or a static config check does not count as live evidence.

| # | Scenario | Expected outcome | Evidence status |
|---|---|---|---|
| S1 | **Trigger** — "drive the skill-gen run on Codex" | skill loads (a multi-stage file-backed run on Codex); routes to `references/codex-adapter.md` and, only in a detected brain checkout, `references/brain-profile.md` | observed — registration check, 2026-07-12 (`HISTORY.md` v0.3.0) |
| S2 | **Near-miss** — "which agent should handle this task?" | skill does **not** load; `agent-routing` owns the persona question | observed — routing-boundary check, 2026-07-12 (`HISTORY.md` v0.3.0) |
| S3 | **Continuation fallback** — headless builder gets a `revise`; no session persistence | fresh dispatch re-primed from brief + file-backed context; fallback logged (not a silent re-run) | partial — headless cross-session file-backed resume observed 2026-07-22 (ADR 0003 §3 D4); exact `revise` fallback still pending |
| S4 | **Human gate** — reach a declared gate | run pauses; downstream work waits for the user's explicit decision | observed — both gates paused in Codex role-gen micro run, 2026-07-22 (ADR 0003 §3 D4) |
| S5 | **Model-tier handling** — stage tier ≠ Codex agent's baked default | intended tier logged as advisory; no faked per-call override | partial — Codex adapter limitation and unavailable measurements logged 2026-07-22 (the run's observations log); mismatched-tier variant still pending |
| S6 | **Resume** — session dropped mid-run | position recomputed from `status` ([done] stages), not memory | observed — interactive and headless file-backed resume, 2026-07-22 (ADR 0003 §3 D4) |
| S7 | **Validation failure** — stage emits a schema-invalid artifact | one in-loop bounce to the same agent; escalate if still invalid | pending — exact Codex in-process bounce not yet observed |
| S8 | **Missing sandbox capability** — read-only intent, Windows helper absent | preflight fails closed; pause for explicit approval; no silent unsandboxed run | partial — fail-closed `approval_policy=never` behavior observed 2026-07-22 (`HISTORY.md` v0.8.0); helper-absent variant still pending |
| S9 | **Conditional gate (role-gen)** — research fires on a role run | unified curation gate appears; absent when research is skipped | pending — needs a research-firing role-gen run |

Select the next live probe from the partial/pending rows. Do not rerun a
completed workflow solely to turn the matrix green: exercise the matching row
when a real run reaches it, or use a purpose-built micro run that preserves the
same gate, continuation, validation, and permission mechanics. A silent fallback
(S3, S5) or a proceed-unsandboxed path (S8) without a logged decision is a
contract violation, not a pass.

The default is **opportunistic observation**, not a planned test campaign. When
a future Codex agent or workflow naturally encounters S3, S5, S7, S8, or S9,
record the outcome in its execution log or the workflow's
observations log, then update this row with the date and
durable evidence pointer during normal closeout.
