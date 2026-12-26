---
name: project-instructions
description: >
  Use when creating, auditing, or refactoring project-level agent instructions.
  Trigger when authoring AGENTS.md, consolidating legacy agent instructions, converting /init
  output, pruning instruction bloat, scoping hard constraints, curating command
  lists, or adding skill self-improvement rules.
  Not for maintainer guides, convention references, or operational references
  (`software-documentation`), or repository placement (`project-system`).
theme: agents
version: v0.15.0
---

# Project Instructions

## Scope and boundaries

Write and audit project-level agent instructions in `AGENTS.md`: rules that change an agent's next action, non-obvious navigation, verification commands, and pointers to deeper guidance.

Use `software-documentation` for maintained conventions, architecture, and operational lookup; `design-document` for decisions and rationale; `project-system` for placement and lifecycle; `role-design` for role files; and `skill-design` for skill files.

## Rules

- Apply one inclusion gate: would the agent likely make a consequential mistake without this instruction? A credible foreseeable failure is sufficient; repeated incidents are evidence, not a prerequisite.
- Write present-tense rules. Keep dates, incidents, rejected alternatives, and change narratives in decisions, ledgers, or Git. Retain a historical fact only as an instruction that still changes current behavior.
- Scope rules to the folder and consumers that actually load them. Omit inherited rules unless explicitly overriding them. Hoist a broadly applicable rule only when all affected consumers inherit the destination and that edit is authorized. Otherwise retain necessary local coverage or propose a global follow-up.
- Give each rule one authoritative home. Other sections may point to it when needed; exclude prompt fluff, generic defaults, temporary state, secrets, contradictions, and standalone instruction-maintenance sections.
- Keep files under 200 lines and roughly 12 KB, whichever binds first. Prune rather than packing unrelated rules into denser prose. These file budgets do not replace the runtime's configured limit for the inherited instruction chain.
- Reserve `IMPORTANT` / `YOU MUST` for at most 1–3 high-impact rules. Use bold sparingly for phrases that must survive skimming, roughly one per 25 lines; ordinary-rule emphasis competes with those constraints for attention.
- Keep detailed executable contracts in their implementing code and tests. Before copying flag semantics, schemas, or exit-code rules, inspect those sources. Retain only clauses needed before opening them, with a pointer to the relevant implementation or test. Tests establish implemented behavior; reconcile disagreements with intended policy rather than treating tests as automatic authority over instructions.
- In References entries, put the task context first and the path last: `For <lookup context>, see <path>` or `Before <action>, read <path>`. Use lookup cues for optional consultation and prerequisite cues only for required reading; preserve that distinction when rephrasing existing entries. Prefer naming a skill and letting its router select a reference. Cite a skill reference directly only when a precise phase needs that file. A passive path does not load content; imports and mandatory-read instructions do.
- Generate and maintain `AGENTS.md` as the sole, canonical project instruction file shared by Claude, Codex, and Copilot; never create a provider-specific importer. Before migrating a `CLAUDE.md`, or when a runtime does not load `AGENTS.md`, read `references/legacy-migration.md`.
- Put new runtime-neutral contracts in neutral homes, with provider directories as thin adapters. Preserve a repository-declared provider-namespaced canonical manifest only when every supported runtime demonstrably consumes it. Document that exception; label provider-specific contracts.
- Role files own skill bindings. Fix unreachable bindings through manifest or vendoring mechanisms; copying them into project instructions does not provide a load path.

## Workflow

For a bounded edit, inspect the affected instructions and their authority, apply the change, and perform the relevant verification below. Creation, restructuring, and explicit audits also need the following preparation:

1. Read the tree, README, stack signals, and applicable instruction chain. When top-level metadata is thin, inspect tutorials, vignettes, examples, and design notes for non-obvious mistake-preventing specifics.
2. Resolve material uncertainty about scope, commands, or hard constraints. Audit existing rules against the actual tree and implementation; consult history when needed to establish whether a rule has been superseded.
3. Before pruning or relocating a rule, search for callers citing its section. Preserve the cited location or update affected callers within authorized scope. If callers cannot be updated, retain the location or a useful pointer.
4. Organize the draft using the section guide below. Omit empty or generic sections; use `references/template.md` when a scaffold helps.

### Section guide

1. **Overview** — 1–3 sentences on purpose and scope, or a README pointer.
2. **Repo Map** — non-obvious paths needed before choosing where to work.
3. **Key Commands** — exact entry points needed to verify changes.
4. **Repo-specific rules** — likely mistakes before deeper guidance opens.
5. **Workflow** — procedures used in nearly every session; route occasional procedures to their owner.
6. **Skill self-improvement** — for repositories using skills or roles when inherited guidance does not already cover the loop, or a local difference matters. Load `references/skill-improvement.md` when authoring this section.
7. **Hard Constraints** — high-impact, difficult-to-reverse mistakes.
8. **References** — deeper guidance selected by task condition.

## Verification

Check the result for current authority, consequential behavioral purpose, working references, and duplication with governing instructions. Check cited headings and callers affected by moves, and review emphasis against the rules.

Scale additional checks to the change:

- For changed commands, confirm the actual shell and entry point. Run safe, relevant checks under `testing-policy`; disclose commands left unverified and why. Distinguish invalid invocations from valid commands reporting baseline failures. A nonzero exit alone does not justify deleting a command.
- For explicit staleness audits, compare claims with the source tree and configuration in both directions: resolve cited targets, then inspect tracked directories, submodules, and auto-loaded configuration that could falsify those claims. Resolve linked targets before declaring dependencies absent.
- For routing, activation, or portability changes, trace fresh-machine activation and skill reachability for affected runtimes. Existing local links alone do not establish the bootstrap contract. Inspect unrelated runtimes only when shared changes could affect them.
- For loading changes or size concerns, measure the relevant instruction chain against the configured runtime limit as well as individual file budgets. Routine bounded edits need no whole-chain size report.

Repair change-induced failures or state their disposition. Report changed behavior, relevant checks, omissions that matter, and remaining limits. Inspection does not establish fresh-session runtime adoption.

## References

- For examples of shell invocation failures, reverse staleness, contract duplication, or instruction boundaries, see `references/instructions.md`.
- For a scaffold when creating or restructuring an instruction file, see `references/template.md`.
- Before authoring an improvement loop, read `references/skill-improvement.md`.
- Before migrating a `CLAUDE.md` or diagnosing `AGENTS.md` discovery, read `references/legacy-migration.md`.
