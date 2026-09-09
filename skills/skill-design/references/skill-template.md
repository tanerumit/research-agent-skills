# Skill Template

Annotated portable template for owned agent skills. Resolve the destination
from the active runtime or repository profile.
Load this before drafting or refactoring a skill.

## Template

```yaml
---
name: skill-name-in-kebab-case
description: Use when [specific triggering conditions, contexts, symptoms, and near-misses that should load this skill].
background:
  - optional-context.md
# Add repository-specific metadata only when an active profile requires it.
---
```

```markdown
# Skill Name

## Scope

One short paragraph stating what this skill helps agents do, what context it
assumes, and where its authority starts and ends.

## Non-Goals

- Similar concern owned by another skill or role.
- Task that looks related but should not trigger this skill.

## Operating Rules

- Imperative, testable rule.
- Rule that explains the reason when it prevents common misuse.
- Cross-reference existing skills by name instead of copying their workflow.

## Workflow

1. Default sequence for using the skill.
2. Include branch points only when they affect behavior.
3. End with verification or handoff.

## Verification

- State the lightest structural checks the designer should run.
- Name any handoff needed to `skill-maintenance`: score-only review,
  remediation review, trigger/eval benchmark, or batch portfolio review.
- Name any handoff needed to the target repository's bridge for manifest,
  activation, metadata, or vendored-skill wiring.

## References

- `detail.md` — load when a task needs the extended reference.
- `bibliography.md` — load when resolving a citation to bundled
  metadata and a portable URL. Required when the skill cites external sources
  and the repository has no equivalent bundled convention.
- `scripts/tool.py` — use for deterministic or repetitive work.
- `assets/template.ext` — reuse when producing a standard artifact.
```

## Frontmatter Rules

- `name` matches the directory and uses lowercase kebab-case.
- `description` is the main trigger signal. Start with "Use when..." and name
  the contexts that should load the skill. Avoid workflow summaries; agents may
  follow the description instead of reading the body.
- `background` is optional. Use it only for durable context that helps interpret
  the skill. Point only to bundled sibling files or portable URLs.
- Add `theme`, `version`, provider fields, or other metadata only when the
  active runtime or repository profile defines their meaning and validation.
- Do not add role-only fields such as `subclass`, `pipeline`, `skills`, or
  `handoff`.
- Do not add presentation-only fields such as `cssclasses`. Skill files are kept
  lean and consumer-agnostic; leave rendering to the reader's environment.

## Body Rules

- Keep `SKILL.md` as the operating layer: scope, non-goals, rules, workflow,
  verification, and reference router.
- Put bulky material in sibling resources:
  - `references/` for rubrics, long examples, API notes, templates, and
    decision guides.
  - `scripts/` for deterministic helpers privately owned by this skill. Before
    placing code here, apply `references/executable-placement.md`: host
    application code stays with the host, and multi-consumer code belongs in a
    shared library or tool.
  - `assets/` for files reused directly in outputs.
- Prefer one strong example or template over many generic examples.
- If the skill needs scoring, benchmarking, pressure scenarios, or independent
  quality judgment, hand off to `skill-maintenance`.

### Hand-computed numerical examples

Worked numerical values in a skill body — parameter calculations, expected
outputs, unit-test expected values — carry an executable snippet in Python (or
an equivalent) that produces the same values, plus a one-line self-attestation
in prose (e.g. *"These values were verified by direct computation
YYYY-MM-DD."*).

Wrong hand-computed expectations are worse than absent ones: a correct
implementation matching the actual closed-form will be rejected as "wrong"
against the doc, and the doc is the load-bearing artifact. Motivation: the
2026-05-29 abcd-model audit cycle-1 caught a `Y_1 ≈ 184.7` claim that should
have been `Y_1 ≈ 233.57`.

### Positive phrasing

Opus 4.7 follows negative commands literally and attaches them to the next
clause — `do X instead of Y` works better than `don't do Y`. State what the
agent should do, not just what to avoid.

Treat an all-caps `ALWAYS`/`NEVER` as a yellow flag: reframe it as the action
to take and explain why it matters, so the agent understands the reasoning
instead of obeying rote emphasis.

## Bibliography format

When a skill cites external sources, keep enough metadata and a portable URL in
the skill package to resolve the claim without another repository. Follow the
active repository's citation profile. If none exists, use a simple
`bibliography.md` with a `# Bibliography` heading and one complete
entry per paragraph, and link to it with ordinary Markdown.

Do not depend on an external citation database, absolute path, or
repository-local source archive. Repository-specific citation syntax belongs in
an optional profile; the brain convention is in `references/brain-profile.md`
relative to the parent `skill-design` package.

## Review Notes

Before activation, check:

- The description uniquely distinguishes this skill from adjacent skills.
- The body does not assume a single calling role unless the skill is explicitly
  role-specific.
- Cross-references name skills directly and avoid force-loading large files.
- Verification handoff is proportional to risk: structural check for small
  guidance, `skill-maintenance` review for meaningful behavioral changes, and
  benchmarks for trigger-sensitive or high-risk skills.
- If the skill cites external sources, bundled metadata resolves every citation
  without another repository.
- Distributable skill files contain no absolute paths or repository-local
  dependencies outside the skill directory.
- Skill-local executables have one capability owner, a standalone portable
  contract, and tests outside the authoring repository; host applications do
  not import them through undeclared path manipulation.
- Repository-specific skills that contain local paths state that scope
  explicitly and use those paths only as operational targets or policy
  authorities.
