# Roles and Skills — design guide

Methodology and examples extending the parent skill's operational decision test. Load relevant sections for an unresolved boundary or subclass question; routine edits need no full-guide read. Resolve artifact locations from the active runtime or repository profile.

---

## 1. The core distinction

A **role** has workshop and produces a deliverable. It is invoked to do work. A **skill** is reference material consulted while doing work. It is loaded inside a role.

Put crudely: *a role is who is doing the job; a skill is what they read on the way there.*

**Workshop** means the capability can choose approach, structure the work, determine completion criteria, and return a bounded deliverable or decision. A role without real decision-making responsibility is usually a skill — or a mode inside a broader role — not a standalone role.

Two operational consequences flow from this:

- Roles are routed to by the pipeline (or by Claude Code's Task tool via `description`). Skills are pulled in by whichever role has been routed to.
- A role's frontmatter defines *when it gets called* (`description`) and *how it fits the pipeline* (`pipeline`, `handoff`). A skill's frontmatter defines *when its knowledge should be consulted* (`description`).

---

## 2. Role subclasses

Declare one primary responsibility. A role may implement, review, test, or coordinate within its bounded assignment; those activities do not alone require separate roles. Preserve independent evaluation when the assignment requires it.

### Execution roles
Produce the primary artifact directly — code, documents, analyses, figures, designs. The majority of roles. Pipeline input is typically `original` or `all`. Verification often executable (tests pass, doc renders, code runs). Examples: `r-developer`, `academic-writer`, `geospatial-analyst`, `technical-writer`.

### Orchestration roles
Decompose work, sequence roles, integrate their outputs, and verify the combined result. The deliverable may be a decision, plan, or coordinated artifact. Pipeline typically consumes `all`; handoff contracts matter. For example, `agent-architect` owns portfolio decisions and capability specifications.

### Evaluation roles
Assess outputs against criteria and produce a judgment, critique, or verdict. Consume `previous` by default. Verification traces every finding to a specific claim, line, or inference in the input. Examples: `artifact-auditor`, `academic-reviewer`, `critical-thinker`, and `model-validator`.

**Design implications.** Match verification to the deliverable: execution checks the artifact, orchestration checks the combined result, and evaluation traces findings to inputs. Separate an independent auditor from authority to rewrite its subject. Prefer a mode for related work that needs no separate authority, as with `python-engineer` and `r-developer` implementation/review/test modes.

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

*Example.* Designing a presentation *is* the work: it decides the deck, its audience and what counts as done. Role (`presentation-designer`). Producing the `.pptx` file supports that work, so the format knowledge is a skill (`pptx`).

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
| **Naming** | Actor or deliverable-oriented (`r-developer`, `technical-writer`) | Tool, technique, or domain-knowledge-oriented (`r-discipline`, `quarto`, `hydro-indicators`) |

A useful mental model: the **pipeline** manipulates roles; **roles** manipulate skills; skills carry the domain truth.

Templates live in dedicated skill reference files. Load whichever applies when authoring:

- `role-template.md` — annotated role skeleton, frontmatter rules, drift rule, verification notes.
- `skill-design/references/skill-template.md` — annotated skill skeleton, frontmatter rules, progressive-disclosure layout, and review notes.

---

## 5. Worked examples

Load `worked-examples.md` when a boundary call resembles a settled case: Quarto, PowerPoint, Git, R, model validation, release management, or a tool-defined workflow.

## 6. Anti-patterns

**Tool-named role that's really a wrapper around a skill.** If a role's only job is to invoke a single skill and format its output, it's adding a hop without adding workshop. Collapse it into the skill being loaded from an appropriate content role.

**Skill that describes a deliverable.** If a skill reads like "write a grant proposal," it is a role in disguise. Grant writing makes structural, rhetorical, and strategic decisions across an entire document — that is workshop, not reference material. Split into a role (decision-making) plus skills (`docx`, funder-specific formatting).

**Policy buried in a role.** If a role's Rules section enforces constraints that apply across other roles (style, reproducibility, security, release discipline, citation protocol), extract them into a policy skill and have the role load it. Shared constraints that live in one role can't be applied by others.

**Role with no skills and no handoffs.** If the role is small enough to fit its entire knowledge base inline and has no downstream, it is probably too narrow to deserve its own file. Consider folding it into a broader role as a mode.

**Missing Verification section.** A role that says what it returns without stating how it knows the return is correct is undershipped. Add the section before promoting the role.

**Conflicting authority.** An independent evaluator that also rewrites its subject cannot provide the promised independence. Separate that authority; do not infer the same conflict from an executor checking its work or coordinating a bounded subtask. Split only when distinct deliverables or independence justify it.

**Skill with pipeline or handoff fields.** Indicates the author intended a role. Either rewrite as a role, or strip the pipeline concerns and reshape as reference material.

**Two roles with near-identical descriptions.** Router can't distinguish them reliably. Merge, or sharpen the descriptions until the trigger signals diverge.

**Skill that assumes a single calling role.** Skills should read as though any legitimate role could load them. Phrases like "when you are reviewing code" belong in a role, not a skill — the skill just says "for reviewing code, follow these conventions."

**Body-description drift.** The role's Scope and Rules describe a richer job than the description claims, or vice versa. Router behavior follows description; anything the body promises beyond description is invisible to routing.

**Persona padding.** Sentences about the role's identity, mission or communication style. Delete the sentence and ask whether the deliverable would change; if not, it only costs reading time.

**Binding that cannot fire in time.** A `when …` condition that no real task of the role meets, or one that is met only after the decision the skill governs. The opposite fault is an unconditional binding for situational expertise, which charges every dispatch its reading cost. Trace one task and note when each bound skill would load.

**Orphan handoff.** A handoff names a receiver whose stated input does not include what this role returns, or unfinished work leaves the role with no named owner. Read the receiver's scope and `pipeline.input` before keeping the handoff.

---

## 7. Lifecycle

Load `lifecycle.md` when deciding whether to retire, merge, split, or demote a role, merge or split a skill, push skill content into sibling files, or update this guide.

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
6. **For a skill:** draft `description`, then follow `skill-design`.
7. **Split check** — does the capability actually span both layers?
   - Yes → write both, and state in each which half is which.

Before editing an existing capability:

- Is its `description` still accurate for what it does in practice? (Update this first.)
- For a role: is its subclass still correct? Are the listed skills still the right ones? Is the handoff chain still correct? Is Verification still valid?
- For a skill: has any other role started consuming it? If so, ensure the description still covers that use. Has the content grown enough to warrant progressive disclosure?
- Run the lifecycle triggers in `lifecycle.md` to decide whether to keep, merge, split, demote, or retire.

---

## 9. File locations

- Roles live at: `agents/<role-name>.md`
- Skills are packages rooted at `<skill-name>/SKILL.md` with optional references, scripts, and assets.
- This guide and the role template are bundled with `role-design`; the skill template is bundled with `skill-design`.
- Repository profiles define inventory locations, activation, and additional metadata.

Update this guide when a decision here proves wrong in practice. Source-of-truth documents earn their keep by being revised when reality teaches better.
