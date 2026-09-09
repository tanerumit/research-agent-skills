# Task brief format

A lean markdown brief that assigns agent-ready work. Output only the task brief — no preface, no trailing explanation.

Use `<PLACEHOLDER>` wherever a required value is unknown. Do not guess.

## Purpose

A task brief is forward-looking: it bounds a unit of work so an agent or contributor can execute it without further clarification. Use for well-scoped implementation or revision tasks. For deeper methodological or architectural design, use `design-document` (`method spec` or `decision record`) instead.

## Complexity gate (before formatting)

Classify the assignment before choosing a format. A large program can otherwise be formatted as one polished brief without first being decomposed.

- **One bounded implementation unit** — a single, independently verifiable change → produce a normal task brief (below).
- **Unresolved architecture** — the approach, interfaces, or trade-offs are not yet decided → hand off to `design-document` (`method spec` or `decision record`) first, then brief the resolved units. A brief cannot bound work whose shape is undecided.
- **Several independently verifiable subsystems** — a program spanning multiple deliverables → produce a **master brief** (see `## Master brief structure` below) plus one **phase brief** per subsystem, each a normal task brief.

## Delivery modes

Choose how the brief reaches its executor:

- **artifact** (default) — a saved file stored beside the governed work (see File placement). Use when a project or job workspace owns the task.
- **inline-prompt** — a self-contained, copy-ready prompt pasted directly into an agent (Claude Code, Codex, or similar), with no saved file. Because nothing external supplies context, the prompt must name its executor, runtime, first-read files, authority boundaries, and first stopping point up front. Read `inline-prompt.md` for the required framing.

## File placement

Save the task brief with the governed work, not in a fixed global path.

- In a project or job workspace, store it with that project's support material.
- In the `writeups` workspace, prefer `jobs/<project>/materials/task-packs/YYYY-MM-DD_<short-slug>.task.md` (legacy directory name kept for back-compat with existing writeup project layouts).
- Use the session's local date.

If no workspace convention exists, use a project-local path that keeps the task brief alongside the work it controls.

## Structure

Use these exact headings:

```
Task Brief — <title>

### Context
### Goal
### Non-goals
### Allowed scope
### Required changes (checklist)
### Commit plan
### Progress
### Validation
### Acceptance criteria
### Output requirements
### Task constraints
```

Two of these are conditional: `Commit plan` appears only when a commit boundary carries a correctness property, and `Progress` only once work has started. Everything else is required.

## Section guidance

**Context**
Start with the canonical ruleset reference if the project has one (e.g., an AGENTS.md, CONTRIBUTING.md, or equivalent). Then include 2–6 concise bullets covering key assumptions relevant to implementation:
- units or data conventions
- scope boundaries
- key parameters or configurations affected
- data selection or filtering rules
- calibration or validation regime

**Goal**
One or two sentences. What success looks like.

**Non-goals**
What is explicitly out of scope for this task.

**Allowed scope**
Files, modules, components, or functions the agent is permitted to touch. If not specified in the conversation, be conservative — list only what was explicitly mentioned.

For complex or authority-sensitive briefs, partition Allowed scope so "permitted" is not read as blanket authorization:
- **Permitted** — touch freely.
- **Approval-gated** — touch only after explicit owner approval; name the gate that releases it.
- **Forbidden / generated** — never touch (generated artifacts, out-of-scope modules).

Scope claims that are COUNTS or BOUNDARIES are hypotheses, not facts. Date them and name the command that produced them (`git grep -c ... `, 2026-01-15), and tell the executor to re-measure before starting. A count written during design is stale by the time the phase runs. A boundary written from recollection — "the only readers are the four entry points" — is the more expensive error, because it reads as complete and an executor has no reason to check it.

**Required changes (checklist)**
Numbered or bulleted list of concrete changes. Each item must be independently verifiable.

**Commit plan** *(conditional)*
Include this section only when a commit boundary carries a correctness property — that is, when landing the same changes in a different order or grouping would leave the tree broken, unattributable, or inconsistent. Four triggers:

- **Moves or renames.** A bare `git mv` breaks every reference the instant it lands — imports, workflow rule/script paths, `source()`/`include` calls, config path strings. State which commit is the atomic move+rewrite (justified as one mechanical transform) or where the transitional re-export shim lands and when it is removed.
- **Staged landings.** Add-new → migrate-callers → remove-old, where each commit must be independently runnable.
- **Contract or key renames.** A change that breaks a consumer, checksum, or pinned identifier must ride in the same commit as the consumers it breaks.
- **Attribution-critical sequences.** Changes whose diffs must each name their own cause (one commit per behavioural cause), so a characterized result can be explained.

One row per commit: **subject · paths · the invariant it preserves**. Omit the section entirely otherwise — most tasks land as one commit and a table restating that is noise.

Where a design document already carries a migration or commit table, **derive this section from it** and cite it; do not author a competing sequence. Commit *grouping* under expensive gates is governed by `Validation` below — the invariant named in a row is the same invariant that decides whether two commits may share one gate.

**Progress**
Track task state. Update as work advances:
- `[x]` completed steps
- `[ ]` remaining steps

Omit if the task has not started yet.

**Validation**
What to run or check to verify the change is correct. Include:
- specific commands or test scopes where known (use `<PLACEHOLDER>` if unclear — do not guess)
- a validation plan if results may change: baseline comparison, metrics, plots or diagnostics, acceptance thresholds

**Name a falsifier for every property the change claims.** For each runtime property — "no network access on a re-run", "zero jobs scheduled when only a horizon changes", "byte-identical output", "resumes from an interrupted state" — state the **observation that would disprove it** and the command that produces it. Design the falsifier before implementing the property. Passing tests are evidence that the code does what its tests say; only an experiment built to fail is evidence that a claimed absence, cache hit, or no-op actually holds. Properties asserting an *absence* are the ones no test suite reaches.

For repository changes, specify a validation ladder and require the agent to report each rung, so cheap early feedback runs before the full gate and prior behaviour is shown intact:
1. **Narrow** — the affected tests or checks only (fastest feedback).
2. **New behavioural tests** — tests added for the new behaviour.
3. **Integration / status** — the project's integration or status gate.
4. **Full gate** — the documented full check suite.
5. **Baseline / non-regression** — compare against prior behaviour to show nothing regressed.

Name which rungs apply; a simple task may need only rungs 1 and 4.

**Give each rung a frequency, not just a position.** Cheap rungs run per edit; expensive rungs (long integration runs, network-bound re-derivation, baseline re-recording) run at named risk boundaries. When an expensive rung dominates the cost, batch the *gate schedule* — never merge commits to save gate cost, because a failing aggregate check then cannot be attributed and bisection re-runs the expensive rung per probe. Two changes may share one expensive gate when they share **one invariant and one cheap falsifier**; keep cache-identity, provenance, and public-contract changes on gates of their own, whatever their expected values.

**Report what each rung caught, not only that it passed.** A rung that failed red and was fixed is the informative record; a log of terminal passes cannot tell a later reader which gate earned its cost, or which gate has never once fired.

**Acceptance criteria**
Conditions that must be true for the task to be considered done. Include rollback criteria if the change is risky: what outcome would trigger a revert.

**Output requirements**
What the agent should produce. If results are expected to change, include a **Results delta** subsection:
- what changed
- why it changed

**Task constraints**
Per-task rules the agent must honour (e.g., "do not modify `config/`", "preserve existing CLI interface", "keep changes compatible with R 4.2"). Distinct from the authoring constraints below, which govern the task brief itself.

For complex briefs, add numbered **human gates** — each stating where the agent must PAUSE and what decision the owner must make before proceeding (e.g., "Gate 1: after drafting the manifest, PAUSE for scope approval before editing runtime files"). State rollback conditions and any destructive-change gate here, so "allowed scope" is never read as immediate authorization to proceed unattended.

## Master brief structure

Fires when the complexity gate classifies the assignment as **several independently verifiable subsystems**. The master brief carries only what spans phases; everything phase-local belongs in that phase's own brief, formatted per `## Structure` above.

Use these exact headings:

```
Master Brief — <program title>

### Goal
### Subsystem map
### Sequencing
### Shared constraints
### Human gates
### Cross-cutting validation
### Phase brief index
```

**Goal**
One or two sentences covering the whole program. Name the design document the program implements when one exists.

**Subsystem map**
One row per phase, carrying enough for a phase to be dispatched without reading the others:

| Phase | Owner | Input | Expected output |
|---|---|---|---|
| P1 | `<role or executor>` | `<artifact or upstream phase>` | `<verifiable deliverable>` |

**Check COVERAGE, not just per-phase coherence.** Every path the program must change belongs to exactly one phase's Allowed scope. A phase table can be internally sound — each row well-bounded, every dependency named — and still leave a directory no row claims. That surfaces mid-program as work with no owner, and it is discovered late because reading the rows one at a time never reveals it. Take the union of the phases' permitted paths and compare it against the program's actual change surface.

**Sequencing**
State dependency order and what may run concurrently. Name the blocking edge for every sequential pair — "P3 after P2" without a reason invites an executor to reorder it. Phases marked concurrent should touch disjoint paths; where they cannot, say which one holds the shared file.

Order *across* phases belongs here; order *within* a phase belongs to that phase brief's conditional `Commit plan` (§ Section guidance). Keep them separately owned — a master brief that sequences individual commits has absorbed its phases' work.

**Shared constraints**
Constraints binding on every phase: interfaces to preserve, conventions to follow, paths no phase may touch. Keep these here rather than repeating them per phase; a phase brief's own `Task constraints` carry only what is local to it.

**Human gates**
Numbered gates naming where the program PAUSES and which decision releases it. Distinguish a gate that releases one phase from a gate that releases the rest of the program.

**Cross-cutting validation**
Checks that only make sense across phases: the full gate, the end-to-end baseline comparison, and any invariant no single phase can verify alone (e.g. "every commit on the branch imports cleanly"). Per-phase rungs stay in each phase brief's `Validation` ladder.

**Phase brief index**
One link per phase brief with its current state (`not started` / `in progress` / `done`). This is the program's progress surface; per-task `Progress` sections stay in their phase briefs.

### Master brief constraints

- Treat the master brief as settled once phase work starts. Record deviations in the affected phase brief's `Progress`, or reissue the master brief with a dated revision line, so an executor who already read the sequencing is not silently overridden.
- Keep required-changes checklists in the phase briefs. A master brief that absorbs its phases' work is one long brief with headings, and loses the independent verifiability the complexity gate split it for.
- Every path the program must touch is claimed by exactly one phase. Unowned and doubly-owned work fail differently — the first stalls the program at the phase that needed it, the second puts two phases in one file — and both are found only by taking the union of the Allowed scopes.
- Prefer forcing a phase's position over choosing it. When a phase must precede another, look for the reason in the LATER phase's own validation ("its rung 1 proves nothing until this lands") rather than in preference. A sequencing edge an executor can re-derive from the briefs is one they will not quietly reorder.

## Constraints

- Aim for ~200–600 tokens. Exceed only when task complexity requires it to avoid ambiguity.
- No full code unless needed to remove ambiguity.
- Scope enforcement: if file paths or function names are missing, restrict to only what was explicitly mentioned in the conversation.
- If the assignment file conflicts with the direct user request, follow the user request and state the override.
