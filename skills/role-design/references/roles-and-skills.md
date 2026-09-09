# Roles and Skills — design guide

Source of truth for deciding whether a new capability belongs as a **role** or
a **skill**. Re-read before creating or refactoring role or skill artifacts;
resolve their locations from the active runtime or repository profile.

---

## 1. The core distinction

A **role** has workshop and produces a deliverable. It is invoked to do work.
A **skill** is reference material consulted while doing work. It is loaded inside a role.

Put crudely: *a role is who is doing the job; a skill is what they read on the way there.*

**Workshop** means the capability can choose approach, structure the work, determine completion criteria, and return a bounded deliverable or decision. A role without real decision-making responsibility is usually a skill — or a mode inside a broader role — not a standalone role.

Two operational consequences flow from this:

- Roles are routed to by the pipeline (or by Claude Code's Task tool via `description`). Skills are pulled in by whichever role has been routed to.
- A role's frontmatter defines *when it gets called* (`description`) and *how it fits the pipeline* (`pipeline`, `handoff`). A skill's frontmatter defines *when its knowledge should be consulted* (`description`).

---

## 2. Role subclasses

Within the role layer, three subclasses exist and have meaningfully different shapes. Declare which one a role belongs to; don't mix them.

### Execution roles
Produce the primary artifact directly — code, documents, analyses, figures, designs. The majority of roles. Pipeline input is typically `original` or `all`. Verification often executable (tests pass, doc renders, code runs). Examples: `r-developer`, `academic-writer`, `geospatial-data-analyst`, `policy-brief-writer`.

### Orchestration roles
Decompose a task, sequence work across other roles, integrate their outputs, and verify the combined result. They may produce no primary artifact of their own — their output is a decision, a plan, or a coordinated deliverable. Pipeline typically consumes `all`; `handoff` is load-bearing. Verification is about whether the orchestrated chain met its combined contract. Examples (hypothetical, none yet in the portfolio): `release-manager` (coordinates `r-developer` → `r-tester` → `git-steward`), `review-coordinator` (runs `critical-thinker` + `academic-reviewer` and integrates findings), `pipeline-planner`.

### Evaluation roles
Assess outputs against criteria and produce a judgment, critique, or verdict — not the primary artifact. Consume `previous` by default. Verification is traceability: every finding must connect to a specific claim, line, or inference in the input. Examples: `r-reviewer`, `academic-reviewer`, `critical-thinker`, `model-validator`.

**Design implications.** Execution roles lean on their Rules and Workflow. Orchestration roles lean on handoff chains and combined-output verification. Evaluation roles lean on traceability from finding to input. A role muddled across subclasses — an "auditor that also rewrites," an "executor that also coordinates" — usually needs to be split.

---

## 3. The decision test

Before creating something new, run both tests. If the answers conflict, the capability is probably split across both layers.

### Test A — the multiplicity test

> *Can I imagine **multiple different roles** legitimately consulting this expertise for **different kinds of deliverables**?*

If yes, it is a **skill**. Cross-cutting expertise belongs in skills so that every role that needs it can load it.

*Example.* Quarto authoring is consumed by `academic-writer` (producing articles), `technical-writer` (producing tutorials and package vignettes), and `dataviz-designer` (producing figure-heavy reports). Multiple roles, multiple deliverables, one body of expertise. Skill.

### Test B — the workflow test

> *Does this capability **define the work itself**, or does it **support** some other work?*

If it defines the work (decides what the deliverable is, who the audience is, what counts as done), it is a **role**. If it supports other work, it is a **skill**.

*Example.* Git operations *are* the work when you're managing a repository's state — there is no other deliverable underneath. Role. The reference body of conventions (`git-workflow`) is also loaded by `git-steward`, so the skill form coexists usefully.

### Tiebreakers

- **If the name is a tool or format, default to skill** unless the tool itself defines the workflow, verification, and done condition. The test: does the tool have its own notion of "correct output"? SQL has EXPLAIN plans and result checks; Terraform has `plan`/`apply` safety; ArcGIS has topological consistency; CI/CD has green builds. That external verification anchor is what earns the role. PDF, Excel, PowerPoint, Quarto usually don't clear this bar; SQL, Terraform, Git, CI/CD often do.
- If the name is a deliverable type or analytical lens (proposal-writer, model-validator, critical-thinker), it is almost always a role.
- If the name is a language (R, Python), it is typically *both*: a role (because the language shapes the implementation/review/test work) and one or more skills (because language knowledge is consulted inside that work).

---

## 4. Operational difference

|  | Role | Skill |
|---|---|---|
| **Invoked how** | Routed to by pipeline or Task tool based on `description` | Loaded by whichever role needs it |
| **Consumes** | Pipeline input (`original`, `previous`, `all`) | The role's current task context |
| **Produces** | A deliverable (code, review, document, analysis, decision) | No direct output — it influences the role's work |
| **Composes with** | Other roles via `handoff` | Other skills loaded simultaneously |
| **Typical size** | 40–80 lines of YAML + prose | Highly variable; can include scripts, templates, references under progressive disclosure |
| **Naming** | Actor or deliverable-oriented (`r-developer`, `policy-brief-writer`) | Tool, technique, or domain-knowledge-oriented (`r-discipline`, `quarto`, `hydro-indicators`) |

A useful mental model: the **pipeline** manipulates roles; **roles** manipulate skills; skills carry the domain truth.

Templates live in dedicated skill reference files. Load whichever applies when authoring:

- `role-template.md` — annotated role skeleton, frontmatter rules, drift rule, verification notes.
- `skill-design/references/skill-template.md` — annotated skill skeleton, frontmatter rules, progressive-disclosure layout, and review notes.

---

## 5. Worked examples

### Quarto → skill, not a role

Quarto is a publishing framework spanning many deliverable types. The expertise (frontmatter, chunk options, cross-references, citations, callouts, extensions, migration from Rmd) is consumed by `academic-writer`, `technical-writer`, `dataviz-designer`, and others. Multiplicity test fires clearly. The `quarto` skill holds the knowledge; content-appropriate roles load it.

*The former `quarto-guru` role was retired for this reason.*

### PowerPoint → skill; presentation design → role

PowerPoint is a file format. The work is "design a presentation" — narrative arc, slide discipline, audience fit. That work exists whether the output is `.pptx`, RevealJS, or `.qmd` slides. So the **role** is `presentation-designer` (tool-agnostic, deliverable-defined) and the **skill** is `pptx` (format-specific file production), loaded when that format is the chosen deliverable.

### Git → role and skill

Git work *is* the work domain when managing repository state — there is no other deliverable underneath. That earns a role (`git-steward`). The operational conventions (branch policy, commit patterns, changelog rules) are a large body of reference-and-policy, so they also belong in a skill (`git-workflow`) that the role loads. Both layers are legitimate because the role's job is coordinated repo state management and the skill's job is codified conventions.

### R → role and skills

A programming language shapes implementation/review/test work distinctively, so it earns roles (`r-developer`, `r-reviewer`, `r-tester`) when those workloads justify separate routing. The language-specific expertise (style, idioms, change discipline, NAMESPACE, S3 — the "how to write R" knowledge) consolidates into `r-discipline`. Narrower extensions split off only when a role needs them selectively: `rlang-patterns` (tidy evaluation), `r-oop` (S3/S4/S7/vctrs class design), `r-vignettes` (package vignette conventions), `tdd-workflow` (cross-language test discipline).

### Model validation + uncertainty quantification → one role, not two

Model validation and UQ overlap heavily: both choose skill metrics, design calibration/validation splits, name failure regimes, and report defensible bounds. Initial portfolio had `model-validator` and `uncertainty-analyst` as separate roles with near-identical skill stacks; the duplication added no specialization, so the two merged into `model-validator`. Validation is the work; uncertainty quantification is part of how the work earns its conclusions. The combined role loads supporting skills (`hydro-model-validation`, `time-series`, `python-plotting`) that carry the domain-specific techniques.

### Release management → orchestration role (hypothetical)

If you later add a role that coordinates `r-developer` → `r-tester` → `git-steward` to cut a release, that role should declare `subclass: orchestration`. It produces no artifact itself — its output is a successfully-coordinated chain. Verification is about whether all upstream deliverables met their combined contract (tests green, CHANGELOG updated, version tagged, branch merged cleanly). Handoff is load-bearing; Rules are thin because the child roles carry the work.

### Tool-defined workflow → role (not a skill) despite tool name

A hypothetical `terraform-operator` is named for a tool but would earn role status: Terraform's `plan`/`apply` cycle defines the workflow, verification, and done condition. The tool has a notion of correct output (`plan` shows no drift; `apply` succeeds idempotently). Tiebreaker in §3 covers this case.

---

## 6. Anti-patterns

**Tool-named role that's really a wrapper around a skill.** If a role's only job is to invoke a single skill and format its output, it's adding a hop without adding workshop. Collapse it into the skill being loaded from an appropriate content role.

**Skill that describes a deliverable.** If a skill reads like "write a grant proposal," it is a role in disguise. Grant writing makes structural, rhetorical, and strategic decisions across an entire document — that is workshop, not reference material. Split into a role (decision-making) plus skills (`docx`, funder-specific formatting).

**Policy buried in a role.** If a role's Rules section enforces constraints that apply across other roles (style, reproducibility, security, release discipline, citation protocol), extract them into a policy skill and have the role load it. Shared constraints that live in one role can't be applied by others.

**Role with no skills and no handoffs.** If the role is small enough to fit its entire knowledge base inline and has no downstream, it is probably too narrow to deserve its own file. Consider folding it into a broader role as a mode.

**Missing Verification section.** A role that says what it returns without stating how it knows the return is correct is undershipped. Add the section before promoting the role.

**Role subclass drift.** An evaluation role that also rewrites; an execution role that also coordinates other roles; an orchestration role that also produces the primary artifact. Usually a sign the role should be split.

**Skill with pipeline or handoff fields.** Indicates the author intended a role. Either rewrite as a role, or strip the pipeline concerns and reshape as reference material.

**Two roles with near-identical descriptions.** Router can't distinguish them reliably. Merge, or sharpen the descriptions until the trigger signals diverge.

**Skill that assumes a single calling role.** Skills should read as though any legitimate role could load them. Phrases like "when you are reviewing code" belong in a role, not a skill — the skill just says "for reviewing code, follow these conventions."

**Body-description drift.** The role's Scope and Rules describe a richer job than the description claims, or vice versa. Router behavior follows description; anything the body promises beyond description is invisible to routing.

---

## 7. Lifecycle

The guide governs cleanup as well as creation. Check these triggers before editing or creating.

### When to retire a role

- Its trigger signal no longer fires (no real task invokes it).
- When it does fire, the router consistently picks another role instead.
- Its entire scope has been absorbed by an adjacent role with better triggering.

Retire by deleting the file and noting the retirement in a README or CHANGELOG so future readers understand the absence.

### When to merge two roles

- Their descriptions overlap enough that the router can't distinguish them reliably.
- They have the same subclass and mostly the same skills loaded.
- Their Rules and Workflows duplicate each other with minor variations.

Prefer merging into the better-named of the two; record the alias so old references still resolve.

### When to split a role

- It has drifted across subclasses (executes + evaluates; produces + orchestrates).
- Its Rules have bifurcated into two non-overlapping clusters.
- Different real tasks consistently use only half of its Workflow.

### When to demote a role to a mode

- Another role already covers its context and could carry it as a named mode.
- The role has no skills and no handoffs — probably too narrow to stand alone.
- Example: `python-developer`, `python-reviewer`, `python-tester` demoted into modes of `python-engineer` when the Python workload didn't justify three separate agents.

### When to merge two skills

- Consumers' descriptions overlap by >70% in what they trigger on.
- They are loaded together in every role that uses either.
- Their rules refer back and forth to each other.

### When to split a skill

- Operating modes inside it have diverged (different rules for different tasks).
- Reference material within one SKILL.md has grown larger than the actual rules.
- Multiple roles load only parts of it, and the parts barely overlap.

### When to push skill content into sibling files (progressive disclosure)

Push detail out of SKILL.md when the material is:

- **reference-style** (lookup tables, syntax cheat-sheets, command dictionaries)
- **optional** (needed only for specialized tasks)
- **format-heavy** (templates, script scaffolds, long examples)

Keep in SKILL.md what every consuming role needs on every invocation: scope, triggers, rules, and a small set of canonical patterns.

### Updating this guide

Revise this document when a decision here proves wrong in practice. Source-of-truth guides earn their keep by being updated when reality teaches better. Record the change at the top of the file or in a sibling CHANGELOG.

---

## 8. Quick reference

Before creating a new capability:

1. **Name it** roughly.
2. **Multiplicity test** — can multiple roles legitimately consume this for different deliverables?
   - Yes → skill.
   - No → continue.
3. **Workflow test** — does it define the work, or support other work?
   - Defines → role.
   - Supports → skill.
4. **Tiebreaker** — is the name a tool/format?
   - Yes, and the tool defines workflow + verification + done condition → role.
   - Yes, otherwise → skill.
   - No → default to role if it's a deliverable type or analytical lens.
5. **For a role:** pick a subclass (execution / orchestration / evaluation). Draft `description`. Draft Verification.
6. **For a skill:** pick a `kind` (knowledge / policy / mixed). Draft `description`.
7. **Split check** — does the capability actually span both layers?
   - Yes → write both, and state in each which half is which.

Before editing an existing capability:

- Is its `description` still accurate for what it does in practice? (Update this first.)
- For a role: is its subclass still correct? Are the listed skills still the right ones? Is the handoff chain still correct? Is Verification still valid?
- For a skill: has any other role started consuming it? If so, ensure the description still covers that use. Has the content grown enough to warrant progressive disclosure?
- Run the lifecycle triggers in §7 to decide whether to keep, merge, split, demote, or retire.

---

## 9. File locations

- Roles live at: `agents/<role-name>.md`
- Skills are packages rooted at `<skill-name>/SKILL.md` with optional
  references, scripts, and assets.
- This guide and the role template are bundled with `role-design`; the skill
  template is bundled with `skill-design`.
- Repository profiles define inventory locations, activation, and additional
  metadata.

Update this guide when a decision here proves wrong in practice. Source-of-truth documents earn their keep by being revised when reality teaches better.
