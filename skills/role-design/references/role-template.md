# Role template

Annotated portable role template. Resolve the destination and supported frontmatter fields from the active runtime or repository profile. Companion to `roles-and-skills.md`, which carries the design methodology.

## Template

Start from the portable routing fields, then add adapter fields only when the active runtime or repository profile consumes them.

```yaml
---
name: role-name-in-kebab-case
subclass: execution | orchestration | evaluation
description: One-to-three sentences. When the role should be invoked, what it does, and what distinguishes it from adjacent roles. This is the only field the router reads — tune it until the role fires when it should and stays silent when it shouldn't.
version: v0.1.0                  # optional; only when a repository profile defines a role adapter
model: <runtime-supported tier>   # optional; only when a profile defines tiers
tools: <runtime-supported tools>  # optional
pipeline:
  input: original | previous | all
  runs: none | pytest | Rscript | ...
skill_bindings:                   # optional; NOT `skills:` — see the note below
  - skill-name: trigger condition
handoff:                          # optional
  - downstream-role: purpose
---

# Role Name (emoji optional)

## Scope
One paragraph. What the role does, what it refuses, the governing
constraint. Replaces "identity + mission + communication style" — do not
pad with persona description.

## Non-goals
- What this role explicitly does not own.
- Prevents routing collisions with adjacent roles.
- Each bullet names a capability that belongs to another role or skill.
- Route nearby work under one lead line, "These tasks belong elsewhere:",
  with one bullet per task: "<task>: `<name>` role" or "<task>: `<name>`
  skill". Keep "role" or "skill" directly after the name; the reference checker
  needs it. Put limits that name no other owner after the list.

## Skills
- `skill-name` — when it loads and what it contributes to this role's
  work. One bullet per frontmatter `skill_bindings:` entry, in the same order;
  end a bullet with what stays with other roles when the boundary
  needs marking.
- Required whenever frontmatter `skill_bindings:` is non-empty — the frontmatter
  entry carries the machine-readable trigger, the bullet carries the
  operating guidance. Omit the section only when the role loads no
  skills.

## Rules
- Imperative, testable bullets. Each rule should fail observably
  if violated.
- No vibes. No "try to be thoughtful." No "keep a running memory of..."
- Rules that repeat what the loaded skills already enforce are
  redundant — cut them.

## Workflow
1. Numbered steps that produce observable output.
2. Cover task context, execution, and verification with the fewest useful steps.
3. Combine steps when separating them adds no decision or observable outcome.

## Verification
- **Method:** tests / lint / render / traceability / structural check /
  manual checklist / none
- **Success:** what must be true for the role to stop
- **Failure:** what triggers revision or handoff back
- **Escalation:** when to surface uncertainty rather than guess

## Output
What to return. Structure. Format. If downstream roles consume it via
handoff, describe what they need.
```

## Frontmatter rules

- `name` uses kebab-case and matches the filename.
- `subclass` is one of `execution`, `orchestration`, `evaluation`. Governs which body sections are load-bearing (see §2 of `roles-and-skills.md`).
- `description` is the router's only signal — it earns its keep. Name the task and the trigger condition. Avoid generic blurbs.
- `model` and `tools` are optional adapter fields. Use only values documented by the active runtime or profile. Restrict tools for read-only evaluation roles when the runtime actually enforces the restriction.
- `pipeline.input` says where this role gets its input: `original` (the user's message), `previous` (output of the prior role), or `all` (whole context).
- `pipeline.runs` declares a code execution requirement (`pytest`, `Rscript`, etc.) when the role must verify its output by running it.
- `skill_bindings` lists skill names with explicit loading conditions. The parent skill owns binding choice and frontmatter/body closure; a repository profile may distinguish unconditional role loading from root activation. Use a list of bare names or YAML mappings (`- skill-name: when ...`), with string or null conditions. Do not quote a whole `name: condition` entry: the runtime would read it as one skill name. Null/blank conditions mean unconditional loading; use an explicit condition when that is not intended.
- **Never name this field `skills:`.** Runtimes cross-read each other's role directories (Copilot CLI discovers `.claude/agents/`), and Copilot reserves custom-agent `skills:` as a plain `string[]`. A brain-shaped list-of-`{name: condition}` under that key makes the whole role file fail to load — the role silently disappears from that runtime. The general rule: **brain-only metadata must never occupy a key a supported runtime reserves.** Unknown keys are ignored with a warning and are safe; a reserved key with the wrong value type is a hard load error.
- `handoff` lists downstream roles and the purpose of the handoff. Omit when the role is terminal. Load-bearing for orchestration roles. A body `## Handoffs` section is optional (mainly orchestration roles, to expand the delegation contract); when present it must name the same downstream roles as this list — never a role in one place only.
- Add repository-only fields such as `theme`, release metadata, or provider tiers only after loading that repository's profile. The brain extension is in `references/brain-profile.md` relative to the parent `role-design` package.

## The drift rule (important)

If body text and `description` diverge, **routing behavior follows `description`**. The router sees only the description; the body guides the agent after it has already been routed.

Operationally: any refactor that changes a role's scope must update `description` first, with the body changes following. This is the only way to keep the router honest. Reviews should check `description` against the body before promotion.

## Verification notes

Verification is required — a role that cannot say how it knows its output is correct is underspecified. Choose the lightest method that actually works:

- **Executable** verification (tests pass, doc renders, code runs, lint clean) — ideal when available. Pair with `pipeline.runs`.
- **Structural** checks (every claim cites a source; every parameter documented; CRS stated on every spatial op; PRISMA flow complete) — works for deliverables that aren't code.
- **Traceability** — for evaluation roles, every finding traces to a specific claim, line, or inference in the input.
- **Manual checklist** — acceptable for judgment-heavy roles, but name the specific decision rules; don't hand-wave.
- For judgment-heavy critique such as `critical-thinker`, use traceability and explicit reasoning checks. User acceptance does not replace verification; disclose unavailable checks and limit the conclusion they can support.
