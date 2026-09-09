# Unified Instructions for Building `AGENTS.md` or `CLAUDE.md`

Use this file for durable, repo-specific instructions that apply whenever an agent works in
that folder. Keep it short, concrete, and scoped. Do not turn it into a second README, style
manual, or giant prompt.

The principles apply to code, docs, data, content, and mixed repos. Adapt examples to the
stack.

---

## The Single Gate

Before adding any line, ask:

**Would the agent likely make a mistake without this line?**

If no → remove it. Every line must materially change agent behavior.

## The Instruction Budget

Instruction capacity is limited. As the file grows, compliance becomes less reliable across
*all* rules. Keep the file short enough that every line is high-signal.

**Symptoms of an oversized file:**
- The agent ignores a rule even when it says MUST or IMPORTANT
- The agent asks questions already answered in the file
- Behavior is inconsistent session to session

**Fix:** prune, then test whether behavior shifts. Keep the file under 200 lines.

---

## Build the File in This Order

### 1. Overview
Write 1–3 sentences covering purpose and folder scope.

Write only rules relevant to this folder/subtree. Do not duplicate broader repo rules unless
this file explicitly overrides them.

If README explains this well, write `See README.md`. Do not repeat the README.

### 2. Repo Map
Add a repo map only if the layout is non-obvious, large, or monorepo-like.

Include only directories needed for navigation. Flag read-only or off-limits paths.

### 3. Key Commands
List the exact commands the agent needs to verify its own changes.

For code projects, prioritize:

- install/setup
- run/build
- test (single file or module preferred during iteration)
- lint/format/type-check
- one critical validation step if needed

For non-code projects, include only commands that produce or validate output, such as a
renderer or schema validator. If there are no commands, omit this section.

Do not list every possible command or duplicate obvious manifest entries.

Execute each command you write, in the shell the repo actually uses, and keep only the forms
that exit clean. Two failure modes survive an existence check: the name resolves to something
else in that shell (PowerShell aliases `R` to `Invoke-History`, so `R -q -e "..."` dies on an
ambiguous parameter), and the call is real but skips its loader (`Rscript -e
"testthat::test_file(...)"` never attaches the package, leaving every function unbound —
`devtools::test(filter = "...")` works). Prefer the invocation portable across the repo's
shells, and leave unverified — saying so — any command that mutates files the file forbids
touching. Note a command's cost when it changes behavior: one taking minutes, or whose scope
pulls in exploratory directories and returns pre-existing findings, invites an agent to kill
it or read the noise as its own regression.

### 4. Conventions
Include only conventions the agent is likely to violate. Most defaults do not need restating.

The template includes starter defaults. Keep only the ones whose absence would cause a
likely mistake.

Generic candidates applicable to any project type:

- file naming conventions (snake_case, kebab-case, etc.)
- encoding and line-ending requirements (UTF-8, LF)
- where generated or output files must be written
- doc update requirements when behavior changes

For code projects, bracket language-specific rules: `[Python]`, `[JS/TS]`, `[CSS]`.

Do not copy a full style guide into the file. Reference it by path instead.

### 5. Workflow
Include only procedures that apply in nearly every session. Move occasional workflows to a
separate doc or skill.

Typical rules:

- run verification commands after changes
- prefer targeted checks during iteration
- update tests or docs when behavior changes
- avoid unrelated reformatting
- confirm checks pass before finishing
- summarize files changed, commands run, results, and unresolved issues

Split completion into two bullets: one for verification, one for the final summary.

Use a separate `Done When` section only for a formal team gate.

### 5a. Skill Self-Improvement
Include this when the repo uses agent skills, local roles, or vendored skill inventories.
It tells agents to surface broadly reusable lessons without promoting one-off project
preferences into shared skill guidance.

Use `references/skill-improvement.md` for the canonical section text. Omit the section
when the repo does not use skills, a parent file already provides the loop, or the file is
near 200 lines and skill work is rare.

### 5b. Auto-commit Allow-list
Include only when the repo defines commands or skills that produce a narrow, well-defined
artifact meant to be committed without separate approval (e.g. a scaffolding command). It is
an *index*, not a rule: name each self-committing command and point to the file where its rule
lives — keep the actual behavior co-located there so the list can't drift, per *State each rule
exactly once*. Commit scope (explicit pathspec) and mode defer to the repo's git workflow. Omit
when the repo has no such commands.

### 6. Hard Constraints
List non-negotiable rules where a violation would be catastrophic or irreversible. Reserve
`IMPORTANT` and `YOU MUST` for these.

Use strong emphasis on at most **1–3 rules**.

Emphasis is one budget, not two. `IMPORTANT` / `YOU MUST` and `**bold**` compete for the same
attention, so bold on ordinary rules is not free decoration — it demotes the constraints that
must land. Keep bold for phrases that have to survive skimming (roughly one per 25 lines) and
count it alongside the tokens during verification. A file can carry a single `IMPORTANT` and
still bury it under two dozen bold spans, passing a token-only check.

Prefer concrete constraints: "Do not make irreversible or high-impact changes unless
explicitly requested or the task clearly requires them."

Typical constraints:

- never commit secrets, tokens, or API keys
- do not edit generated files or lockfiles unless required
- do not change CI, deployment, or infra without explicit instruction
- do not change public-facing interfaces without explicit instruction

### 7. References
Point to deeper docs by path. Do not inline or `@`-embed large files. Give each entry a
trigger cue in the form `` `path` — read when <situation> ``. The path alone is inert; the
"read when" clause is what routes the agent to the *right* doc for the task at hand and is
what makes the line clear the single gate. Keep the cue to one terse clause, not a sentence
of prose — the value is the trigger, not description.

```markdown
- `README.md` — the overall system and how the parts fit; start here.
- `docs/architecture.md` — read before changing how components interact.
- `docs/style-guide.md` — read when adding or reformatting code in this repo.
- `docs/api-reference.md` — read for exact signatures when calling an internal API.
```

Group related references and, when a path is not self-evident, add a short label before the
path. Skip the cue only when it would restate the filename (`README.md` is close to
self-evident, but even there a "start here" cue helps a first-time agent).

**Claude Code distinction** (Claude Code only — no Codex equivalent):
- `@docs/architecture.md` — active import, pulled into context on demand
- `See docs/style-guide.md` — passive reference, read when relevant

Use active imports sparingly. Passive references are safer in shared content.

---

## What to Exclude

- Generic AI prompt fluff or vague quality slogans
- Rules that restate the agent's default good behavior
- Copied README text or exhaustive style guides → reference the file instead
- A contract the code already pins. Before inlining behavioral detail — CLI flag semantics,
  config schema, exit-code rules, skip semantics — read the implementing module's docstring
  and grep its tests. If a test pins the contract clause by clause, the instruction file keeps
  only the clauses that change what an agent does *before* it opens the file, plus a pointer
  naming the test. Executable documentation outranks instruction prose: it fails on drift,
  while the instruction copy rots silently. Neither the line ceiling nor the byte ceiling can
  see this duplication — only the grep can.
- Full task playbooks or giant workflow docs → use skill files instead
- Temporary project state, sprint notes, or one-off bugs
- Secrets, tokens, passwords, or sensitive operational details
- Contradictory instructions
- Anything the agent cannot verify or act on directly
- A standalone `Maintenance` section inside the generated file — maintenance guidance
  belongs here, not in the live project file
- Rules from a parent AGENTS.md / CLAUDE.md that already apply — do not duplicate them
  unless this file explicitly overrides them
- Rules that would hold in any of the user's repos — hoist them to the user-level
  `AGENTS.md` and keep only the repo-specific delta here, with a one-line pointer where
  readers would otherwise miss the global rule

---

## Practical Writing Rules

- Keep the file under 200 lines.
- Prefer bullets over long prose.
- Use exact commands or paths, not vague instructions.
- Use local files for local rules.
- Link to deep guidance instead of embedding it.
- When top-level metadata is thin or placeholder, source the concrete rules from
  the repo's own docs (tutorials, vignettes, example scripts, `dev/` notes) — the
  return-shape gotchas and domain conventions that actually trip agents live there,
  not in a generic language-tooling checklist. Point References at those same docs.
- Add rules only after repeated mistakes or recurring ambiguity.
- Remove stale, redundant, or non-actionable instructions.
- State each rule exactly once: when two sections need it, one owns the statement and the
  other points to it — duplicates pass the single gate individually, then drift apart.
- Before pruning or relocating a rule, search the repo for documents that defer to its
  section as canonical (commands, skills, READMEs); a deferred-to rule keeps its substance
  where those references point — tighten only its wording. Treat section headings as part of
  that contract: other docs cite the file by heading name (`AGENTS.md § Repo Map`), so keep
  heading strings verbatim through a rewrite and keep each deferred-to rule under the heading
  its pointer names. Compress in place — relocating a rule to a better-fitting section is the
  tidier structure and orphans the pointer exactly as pruning would.
- During audits, check staleness in **both** directions. Forward: every referenced path,
  command, and section anchor still exists — instruction files rot silently because nothing
  executes them. Reverse: list the repo's tracked top-level dirs and package submodules, plus
  any config the documented commands auto-load (tool profiles, `.rc` files, hook configs), and
  confirm none of it falsifies a stated claim or changes how a documented command behaves. A
  map goes stale because the repo grew, not only because the file decayed, and the forward
  check is blind to that direction.
- During portability audits, inventory artifacts described as canonical,
  shared, unified, or runtime-neutral. Trace each supported runtime from
  fresh-machine setup through activation. A neutral contract must live in a
  provider-neutral home; `.claude/` and `.codex/` should contain thin adapters,
  unless the capability is explicitly provider-specific. Existing links on the
  current machine do not prove the bootstrap creates them.
- Treat it like code: review when behavior goes wrong, prune regularly, test changes.

---

## Shared Use: `AGENTS.md` and `CLAUDE.md`

`AGENTS.md` is canonical; `CLAUDE.md` is a thin importer. Author every repo instruction in
`AGENTS.md` (Codex and most runtimes read it directly). `CLAUDE.md` is a short entry point
that pulls it in verbatim and adds only Claude Code–specific notes:

```markdown
# CLAUDE.md

@AGENTS.md

## Claude Code notes

Use the imported `AGENTS.md` as this repo's single source of truth for agent instructions.
Task-specific user instructions and local rules override it.
```

Never author the same body into both files — one authored file is what prevents the two
from drifting (the same reason a rule is stated exactly once, not copied across sections).
`@AGENTS.md` is Claude Code–only and has no Codex equivalent, but that is fine: Codex reads
`AGENTS.md` directly, so the canonical content reaches both runtimes. This single top-level
self-import is the sanctioned exception to preferring passive references — inside the file
body, still prefer `See docs/foo.md` over `@docs/foo.md` for deep-doc pointers.

Open `AGENTS.md` with a one-line banner marking it canonical, so an editor who lands in
`CLAUDE.md` first is routed to the real file:

```markdown
> **Canonical.** Source-of-truth agent instructions for every runtime: Codex reads
> `AGENTS.md` directly; `CLAUDE.md` imports it verbatim (`@AGENTS.md`). Author repo
> instructions here, never only in `CLAUDE.md`.
```
