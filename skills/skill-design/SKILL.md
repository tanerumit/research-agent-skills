---
name: skill-design
description: >
  Use when creating, redesigning, or editing agent skill files. Trigger when
  writing a SKILL.md, drafting or sharpening a skill description, deciding
  skill scope or non-goals, splitting a skill body into reference files,
  setting reference word budgets, checking that deference between skills is
  reciprocal, or applying skill-maintenance recommendations. Invoke before
  changing any agent skill file. Not for skill scoring or benchmarking (use
  skill-maintenance instead), not role files (role-design), and never a
  vendored _external/ body.
theme: agent-system
version: v0.17.0
---

# Skill Design

## Scope

Design agent skills as reusable operational knowledge.
Create new skills, redesign existing skills, and apply accepted improvement
recommendations from `skill-maintenance`.

This skill has edit authority over skill artifacts.
It does not score, benchmark, or independently judge skill quality; route that
work to `skill-maintenance`.

## Non-Goals

- Do not score, benchmark, or independently judge whether a skill is good; use
  `skill-maintenance`.
- Do not own repository-specific activation wiring, manifest policy, theme
  vocabulary, or vendored-skill protocol; load a repository profile or hand off
  to its bridge capability.
- Do not edit vendored skill bodies. Create or revise owned skills that cite
  vendored source material when needed.
- Do not mechanically apply every maintenance recommendation. Accept,
  reinterpret, or reject findings as design decisions.

## Skill Boundary

A skill is reference material consulted while doing work.
It should be reusable by more than one role or context.

Before drafting, run the role/skill boundary test from `role-design`:

- If the capability produces a bounded deliverable with decision authority,
  it may be a role.
- If multiple roles could consult the expertise for different deliverables,
  it is a skill.
- If both are true, split the capability into a role plus one or more skills.

## Authoring Rules

- Draft the `description` as the routing contract: concrete triggers,
  observable contexts, and near-miss exclusions. Do not summarize the workflow.
- Budget the `description` to about 600 characters with four to five discrete,
  comma-separated cues; keep each cue separate. Scope a domain-named skill to
  the domain, not the workflow that prompted it, and draw triggers from domain
  terms rather than a caller's private rule, file, or stage names.
- Keep `SKILL.md` lean. Put heavy examples, templates, scripts, and rubrics in
  `references/`, `scripts/`, or `assets/` and load them only when needed.
- Budget one reference to about **2,000 words** and split past roughly
  **4,000** — the file is the unit of loading. Split by the questions the
  router asks, giving each router line its own destination.
- Restate a safety-critical invariant inline as a one-line invariant rather
  than moving it behind a load that might be skipped.
- Name an example file by bare filename (`<phase>.md`,
  `python-validation.md`), and write the directory prefix only on paths that
  actually resolve. A dangling reference is a hard score cap.
- Write imperative, testable guidance. Avoid persona, narrative history, and
  broad advice that cannot fail observably.
- Accompany hand-computed numerical values with an executable snippet that
  reproduces them and a dated self-attestation in prose.
- Prefer positive instructions, and treat an all-caps `ALWAYS`/`NEVER` as a
  yellow flag: reframe it as the action to take plus why it matters.
- Reuse existing skills by reference instead of copying their workflows.
- Bundle work that every invocation would otherwise repeat — the same helper
  script, the same multi-step setup — once in `scripts/` and point the skill at
  it. Before moving code, load `references/executable-placement.md` and
  classify its ownership: skill-private executable, host application code, or
  shared tool/library.
- Make deference reciprocal: grep both bodies for the other's name before
  closeout; a zero on either side is the defect. Vendored bodies are exempt —
  carry the pointer on the owned side alone.
- **Keep citations self-contained.** When a skill uses a citable resource,
  bundle the bibliography or reference metadata inside the skill and include a
  portable URL. Follow the target repository's citation profile; absent one,
  use ordinary Markdown links and a bundled `bibliography.md`.
- **Keep distributable skills package-local.** Do not depend on absolute paths
  or files outside the skill directory. A repository-specific skill may use
  local operational targets only when its description or Scope makes that
  repository scope explicit.
- Load a repository profile only after identifying the target. For the brain
  checkout, load `references/brain-profile.md` before closeout.
- Treat maintenance findings as design input, not automatic patches. If a
  recommendation changes scope, trigger behavior, or file structure, make the
  design decision explicitly before editing.
- Apply version and release bookkeeping only when the target repository or
  runtime defines it. Keep the policy in that repository profile rather than
  silently imposing the brain's version and history schema elsewhere.
- Do not run benchmark or score loops here. When the skill needs behavioral
  evidence, hand off to `skill-maintenance`.

## Workflow

1. Clarify capability, consumers, expected tasks, and non-goals. If applying
   recommendations, read the `skill-maintenance` report first.
2. Run the role/skill boundary test.
3. Load `references/skill-template.md` before drafting or refactoring.
4. Draft or revise the frontmatter first, especially `description`. **Before
   drafting or revising `description`, read `references/description-craft.md`.**
5. Shape the body around scope, non-goals, operating rules, workflow,
   verification handoff, and reference router.
6. Add only the sibling files needed for the current skill.
7. When adding or relocating executable code, classify its ownership with
   `references/executable-placement.md`; verify portability and dependency
   direction before choosing `scripts/` inside the skill.
8. Apply accepted maintenance recommendations by editing the underlying design,
   not by mechanically copying suggested text.
9. Apply the target repository's optional profile: release bookkeeping,
   metadata, activation, and vendoring rules.
10. Verify structure, trigger clarity, progressive disclosure, and reference
   integrity.
11. For scoring, benchmarking, pressure tests, or final quality review, hand off
   to `skill-maintenance`.

## Verification

- Confirm the skill has `name`, `description`, clear scope, explicit
  non-goals, operating rules, workflow, verification handoff, and references.
- Confirm `name` matches the directory and uses kebab-case, and that optional
  metadata fields follow the active runtime or repository profile rather than
  invented `theme`, `version`, or release-history requirements.
- Confirm `description` says when to use the skill rather than how the workflow
  proceeds, and that scope and non-goals prevent collision with adjacent skills
  and roles.
- Confirm a domain-named skill covers the domain rather than one workflow:
  triggers are domain terms, not a caller's private rule, file, or stage names,
  and any genuine single-workflow scope is declared in `description` and Scope.
- Confirm referenced sibling files exist, are loaded only when needed, and are
  named rather than copied.
- Confirm no file has grown past its stated budget, and that each router line in
  `SKILL.md` resolves to a file scoped to that question rather than a general
  file it shares with several other questions. **When `SKILL.md` or any
  reference is over its budget, read `references/size-and-splitting.md` before
  cutting.**
- **Run the word check before the release commit of any edit that adds rules.**
  The authoritative figure is the one `skill-score.py` reports; `wc -w` on
  `SKILL.md` and every reference is the quick check and reads a few percent
  lower. A file over its budget blocks the release; land the trim in the same
  commit rather than as a follow-up patch. Adding a lens, a stage, or a gate
  always adds words, and the trim deferred to "after" has three times cost a
  second bump to recover the score.
- Confirm deference is reciprocal: every skill this one defers to names it
  back, and a zero on either side means the boundary is declared but not
  binding. **Before closeout, when two skills touch the same decision, read
  `references/reciprocity.md` and grep both bodies.**
- Confirm distributable skill files contain no absolute paths or
  repository-local dependencies outside the skill directory; replace them with
  bundled sibling references or portable URLs. For explicitly
  repository-specific skills, confirm local paths are operational targets
  rather than hidden citation dependencies.
- Confirm executable placement passes `references/executable-placement.md`
  § Portability contract and § Dependency direction.
- Confirm source-material references are cited through a bundled
  `bibliography.md` or sibling files rather than copied wholesale into
  `SKILL.md`.
- Confirm repository-defined metadata and release bookkeeping only when an
  active profile requires them.
- Hand off manifest and runtime wiring to the target repository's bridge
  capability when one exists.
- Hand off to `skill-maintenance` for scoring, benchmarking, remediation review,
  or verification after non-trivial redesign, naming which one is wanted:
  score-only review, remediation review, benchmark tests, or batch review.

## Output

State changed skill path, routing contract, scope/non-goals decisions, references added, verification handoff, and remaining risk.

## References

- `references/skill-template.md` — portable annotated skill skeleton,
  frontmatter rules, body-layout taxonomy, and review notes.
- `references/description-craft.md` — load before drafting or revising a
  `description`; trigger calibration and domain-coverage checks.
- `references/size-and-splitting.md` — load when `SKILL.md` or any reference is
  over its budget and must be cut.
- `references/reciprocity.md` — load at closeout when two skills touch the same
  decision.
- `references/brain-profile.md` — load only for a detected brain checkout;
  adds its metadata, release, citation, and wiring policy.
- `references/executable-placement.md` — load when adding, moving, or reviewing
  scripts, command helpers, libraries, or other executable skill support.
- `skill-maintenance` — skill scoring, remediation recommendations, benchmark
  loops, and review handoff when available in the active catalog.
