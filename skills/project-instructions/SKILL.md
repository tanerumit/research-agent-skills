---
name: project-instructions
description: >
  Use when creating, auditing, or refactoring project-level agent instructions.
  Trigger when authoring AGENTS.md, consolidating CLAUDE.md, converting /init
  output, pruning instruction bloat, scoping hard constraints, curating command
  lists, or adding skill self-improvement rules.
  Not for maintainer guides, convention references, or operational references
  (`project-reference-docs`), or repository placement (`project-system`).
theme: agent-system
version: v0.14.0
---

# Project Instructions

## Scope

Project-level agent instruction files such as `AGENTS.md`, `CLAUDE.md`, and
equivalents: behavior-changing rules, repo maps, key commands, conventions,
hard constraints, skill self-improvement sections, and bloat audits.

## Non-Goals

- Use `role-design` for role files.
- Use `skill-design` for skill files.
- Use `project-reference-docs` for maintainer references, convention guides,
  current architecture descriptions, operational references, and their bloat
  audits.
- Use `design-document` for architectural or methodological decisions.
- Use `project-system` to decide which folder a document belongs in and which
  lifecycle policy its repository grammar assigns.
- Do not restate defaults, temporary state, secrets, or broad preferences that do not change behavior.
- Treat the role/skill boundary as instruction-file policy versus agent persona design.

Governs how `AGENTS.md`, `CLAUDE.md`, and equivalents are written in Ümit's repositories: short, scoped, and behavior-changing.

## Agent instructions describe the current rule

An agent instruction says how to act **now**. Historical evidence explains how
the rule arose; keep it outside the instruction file unless it changes the next
action.

- **Write an instruction in the present tense, as the current rule.** State what to do; leave out how the rule was arrived at, when it changed, and what it replaced.
- **Route the history to the record, and keep the rule in the instruction.** A measurement, an incident, a rejected alternative, or a per-milestone changelog belongs in the decision record, the ledger, or the commit message.

**Keep a historical fact in an instruction only when it changes what the reader does next**, and then state it as an instruction rather than as a narrative:

| Keep — it changes the next action | Cut — it only explains the past |
|---|---|
| "Identifiers are reused, so translate an older reference through `<map>` before trusting it" | "Renumbered on `<date>`; the old scheme left gaps" |
| "Do not reintroduce the per-member config: nothing in it varied but the filename" | "The per-member config was removed at `<id>`" |
| "Existing names are grandfathered; rename only with a migration note" | "`<name>` was renamed to `<name>` in `<milestone>`" |

**Apply the same rule to wherever the history lands.** Pruning an instruction
file only helps if the destination is itself governed; otherwise the bloat
moves one level up. Classify the destination with `project-reference-docs` and
place it through `project-system`; records may be append-only or
frozen-with-supersession, while current references are maintained in place.

**Audit an instruction against the repository, not against its own prose.** An
instruction describing superseded practice is a defect: check its claims
against the code, the commit history, and the actual file tree before trusting
them. A stale "last updated" line is weaker evidence than one command that
verifies the content.

## The single gate

Before adding any line, ask:

> **Would the agent likely make a mistake without this line?**

If no → remove it. Every line must materially change agent behavior.

## The instruction budget

Instruction capacity is bounded. Bloated files degrade compliance across all rules, not just the extra ones. Keep files under **200 lines** *and* under roughly **12 KB**, whichever binds first — the two ceilings catch different failures. Lines catch sprawl; bytes catch density, and a file of long dense paragraphs blows the byte budget while looking short.

The chain is what the runtime actually reads: the repo file plus any user-level file it inherits, concatenated. Codex reads it once per run against a 32 KiB default cap. Measure the total, not one file.

Symptoms:

- Agent ignores a rule even when it says MUST or IMPORTANT.
- Agent asks questions already answered in the file.
- Behavior is inconsistent session to session.

Fix: prune, then test whether behavior shifts.

## Section order

Build in this order. Omit sections that do not clear the single gate.

1. **Overview** — 1–3 sentences on purpose and folder scope. If README covers this, write `See README.md`.
2. **Repo Map** — only if the layout is non-obvious, large, or monorepo-like. Skip when filenames make structure self-evident.
3. **Key Commands** — commands the agent needs to verify its own changes. Install, run/build, test, lint. Do not list every possible command.
4. **Repo-specific rules** — only rules the agent would likely violate before
   opening a deeper document. Route current architecture, maintainer guidance,
   human-facing conventions, and operational lookup to maintained-current
   references; link them with `read when` cues instead of copying them here.
5. **Workflow** — procedures that apply in nearly every session. Fold completion criteria here unless the team uses a formal Done gate.
6. **Skill self-improvement** — when the repo uses or maintains agent skills; use `references/skill-improvement.md`.
7. **Hard Constraints** — non-negotiable, high-impact rules. Reserve `IMPORTANT` / `YOU MUST` for at most **1–3** rules.
8. **References** — deeper docs by path, each with a trigger cue: `` `path` — read when <situation> ``. The cue is what makes the entry behavior-changing (it routes the agent to the right doc, not just any doc); a bare path list rarely clears the single gate. Prefer passive references (`See docs/foo.md`) over Claude Code `@path` imports for deep docs; the sanctioned exception is `CLAUDE.md`'s single top-level `@AGENTS.md` self-import.

## Rules

- Stay under 200 lines. If the file approaches the ceiling, prune before adding.
- Apply the single gate strictly. Most defaults do not need restating.
- Strong emphasis is one budget, not two. `IMPORTANT` / `YOU MUST` on 1–3 rules at most, *and* `**bold**` reserved for phrases that must survive skimming (roughly one per 25 lines). Bold on an ordinary rule is decorative: it costs bytes and demotes the rules that actually need salience.
- Scope the file to its altitude. Do not duplicate rules from a parent `AGENTS.md` / `CLAUDE.md` unless explicitly overriding; conversely, hoist a rule that would hold in any of the user's repos up to the user-level `AGENTS.md`, keeping only the repo-specific delta (plus a one-line pointer where readers would otherwise miss the global rule).
- State each rule exactly once. When two sections need it, one owns the statement and the other points to it — duplicates pass the single gate individually, then drift apart.
- Reference deep guidance by path; do not inline or `@`-embed large files.
- Do not restate a contract the code already pins. Before inlining behavioral detail (CLI flags, config schema, exit-code rules), read the implementing module's docstring and grep its tests; if a test pins the contract clause by clause, keep only the clauses that change what an agent does *before* opening the file, plus a pointer naming the test. Executable documentation outranks instruction prose — it fails on drift instead of rotting silently. Size checks never surface this duplication.
- **Never cite a path inside a skill's `references/` folder.** Name the skill and let its own reference router send the agent onward. A path named here loads on *every* task, which defeats the progressive disclosure the skill was structured for — the instruction file silently converts an on-demand file into always-on payload. This is the one case where a correct-looking pointer costs more than the rule it supports.
- Budget instruction files in **bytes against the runtime's cap**, not only in lines. A 160-line file of dense paragraphs can exceed 20 KB and crowd a 32 KiB project-instruction limit while passing every line-count check. Measure the whole chain — the repo file plus any user-level file it inherits — since the runtime concatenates them.
- When a repo carries both `AGENTS.md` and `CLAUDE.md`, make `AGENTS.md` canonical and `CLAUDE.md` a thin entry point that imports it (`@AGENTS.md`) plus at most a short Claude Code–specific stanza. One authored file is what keeps the two from drifting — never author the same content into both.
- When an instruction, manifest, command, hook, or setup step claims to be
  runtime-neutral, its canonical source must not live only under a provider
  namespace such as `.claude/` or `.codex/`. Put the neutral contract in
  `AGENTS.md`, `config/`, `scripts/`, or another provider-neutral home; keep
  provider directories as thin adapters. A provider-namespaced canonical file
  is acceptable only when the capability itself is provider-specific and is
  labelled that way.
- Do not restate a role's skill bindings in the instruction file. The role file owns
  them; a copy here loads on every task and drifts from the role. When a repo's roles
  bind skills the repo does not vendor, fix the manifest or the vendoring — the
  instruction file is the wrong lever, and prose cannot give an agent a load path.
- Exclude prompt fluff, restated defaults, temporary state, secrets, contradictions, and standalone maintenance sections.

## Workflow

1. Read the repo: top-level structure, existing README, language/stack signals, any existing `CLAUDE.md`/`AGENTS.md`. When the top-level metadata (`DESCRIPTION`, package summary, root README) is thin, placeholder, or stale, mine the repo's real documentation — tutorials, vignettes, example scripts, design/`dev/` notes — and lift the non-obvious, mistake-preventing specifics (object/return schemas, data-shape gotchas, domain parameter semantics, analysis conventions) into Overview / Conventions / a Key-objects section. A section that only restates generic language/tooling facts fails the single gate.
2. Ask clarifying questions if scope, commands, or hard constraints are unclear.
3. Draft section by section in the order above. For each candidate line, apply the single gate before writing it.
4. Check emphasis. More than three `IMPORTANT` / `YOU MUST` lines — or bold sprayed across ordinary rules — means cut back.
5. Check length on both axes — lines and bytes, plus the chain total against the runtime cap. If either ceiling is exceeded, prune — do not compress by cramming.
6. Before pruning or relocating a rule, search the repo for documents that defer to its section as canonical (commands, skills, READMEs). A deferred-to rule keeps its substance where those references point; tighten only its wording. Headings are part of that contract — other docs cite this file by heading name (`AGENTS.md § Repo Map`), so keep heading strings verbatim through a rewrite and keep each deferred-to rule under the heading its pointer names. Moving it to a tidier section rots the pointer exactly as pruning would.
7. If authoring both `AGENTS.md` and `CLAUDE.md`, put all content in `AGENTS.md` and make `CLAUDE.md` a thin `@AGENTS.md` importer (see `references/template.md`) — do not duplicate the body across both.
8. For a portability audit, inventory every file or command described as
   canonical, shared, unified, or runtime-neutral. Trace setup and activation
   from a fresh machine for each supported runtime. Flag any neutral contract
   whose only source, bootstrap call, or executable path sits under a provider
   namespace; distinguish a thin adapter from hidden canonical logic.
9. Report what changed, what was omitted, and why.

## Verification

Structural check. A finished file must:

1. Stay under 200 lines, **and** report the file's byte size plus the whole chain's total against the runtime's cap (Codex reads the project-instruction chain once per run at a 32 KiB default). A file can pass the line ceiling and still dominate the budget.
2. Use `IMPORTANT` / `YOU MUST` on no more than three lines, and keep decorative bold off ordinary rules — count both.
3. Pass the single-gate test line by line.
3a. Carry no change history: no dated "since / until / used to / no longer", no milestone or board ids, no account of what the document previously said. Where a historical fact survives, confirm it changes the reader's next action and is phrased as an instruction.
4. Reference deep guidance by path, not by inline copying.
5. Omit any section whose content did not clear the single gate.
6. Check staleness in **both** directions on every audit. Forward: every cited path and section anchor still exists, and every command in Key Commands **runs clean when you execute it in the repo's documented shell** — existence is not execution. A binary that resolves to a shell alias (`R` → PowerShell's `Invoke-History`) and a real function called without its loader (`testthat::test_file` with no `load_all()`) both pass an existence check and still fail, silently converting the section the agent verifies its work with into decoration. Skip only a command whose side effects your own Hard Constraints forbid, and say which one you left unverified. Reverse: list tracked top-level dirs and package submodules, plus any config the documented commands auto-load (tool profiles, `.rc` files, hook configs), and confirm none falsifies a stated claim or silently changes documented command behavior. Instruction files rot because nothing executes them — and their maps go stale because the *repo* grew, which the forward check cannot see. Run both directions through resolved targets: vendored agent trees are commonly symlinks into a source repo and ripgrep does not follow symlinks by default, so a repo-wide grep returns nothing and reads as "no such reference" when the reference is real.
7. Keep runtime-neutral contracts in provider-neutral homes. Verify each
   provider adapter points to the same canonical source and that documented
   fresh-machine setup activates it; do not infer portability from equivalent
   filenames already present on the current machine.
8. When the repo vendors agent roles, check that every skill each role names is
   **reachable in the runtime that role runs under** — not merely present in the
   source-of-truth repo. Resolving upstream is not the same as loadable here: the
   shared role prose still tells the agent to use the skill, so an unreachable
   binding fails silently and leaves the same role weaker on one runtime than
   another. Compare each runtime's catalog against the role's bindings, and state
   which runtime you verified.

If a file fails any check, revise before returning.

## References

Consult `references/instructions.md` for full methodology and edge cases. Consult `references/template.md` for a skeletal file. Consult `references/skill-improvement.md` when a repo uses or maintains skills.

Load the references when authoring from scratch or performing a deep audit. The inline rules above are sufficient for routine edits.

Use `project-reference-docs` for current-state project documentation beyond
agent instruction files, and `project-system` for its repository placement and
lifecycle policy.

## Output

- State files changed, line count, **byte size and the chain total against the runtime cap**, strong-emphasis count (tokens and bold), sections omitted, references used, and remaining risk.
- Separate instruction-file edits from role or skill authoring.
