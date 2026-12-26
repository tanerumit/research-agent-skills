# research-agent-skills

Agent skills and roles for research, scientific computing, and repository tooling. Mirrored from a private knowledge repository where they are authored; see "How this repo is produced" below.


## Contents

- `skills/` — 46 skills
- `agents/` — 14 roles

## Start here

These are Markdown instructions for researchers using a file-reading AI
assistant. Skills describe methods; roles define responsibilities and bind
skills for particular tasks. Start with one skill and keep its supporting
files together.

| Task | Entry point |
|---|---|
| Get feedback on a draft without rewriting it | [Writing revision](skills/writing-revision/SKILL.md) |
| Assess the evidence behind a scientific claim | [Claim evaluation](skills/claim-evaluation/SKILL.md) |
| Critique assumptions in a proposal or plan | [Critical thinker](agents/critical-thinker.md), with [claim evaluation](skills/claim-evaluation/SKILL.md) |

### Try a skill

Open this collection in an assistant that can read local files. Give it a
Markdown draft and an explicit task, for example:

```text
Read skills/writing-revision/SKILL.md and the supporting references
it requires for feedback-only mode. Review draft.md for a research audience.
Use ignore-history mode. Focus on clarity, argument structure, and whether
claims are supported by the supplied text. Return feedback only; do not edit
the file or invent evidence. State which review criteria you inferred.
```

Replace `draft.md` with your document's path. The expected result is evaluative
feedback with the governing criteria, selected history mode, and any limits of
the review. This Markdown example needs no document-conversion service.

### Use a role

Read the role's `skill_bindings` and their conditions before using it. For a
first role-based task, load `agents/critical-thinker.md` together with
`skills/claim-evaluation/SKILL.md`, provide a plan, and request a ranked critique
of its assumptions. Load the skill's references as the task requires them.

The role files are source definitions. Fields such as `model`, `pipeline`, and
`skill_bindings` describe the author's setup; copying a role file does not
register a subagent in every assistant. Manual loading is the starting path
here. Native discovery, model selection, and tool permissions need an adapter
for your chosen runtime.

### Copy into a project

Copy the whole selected skill directory, including `references/`, scripts, and
assets. Keep names and relative paths intact. Load additional named skills
when the task calls for them; check the dependency inventory below before
using a role. Record the collection commit you copied so updates are deliberate.

Reading Markdown needs no package installation. Executable examples and
specialist workflows can require their own tools, packages, or services; follow
the selected skill's setup instructions. This collection does not install them.

### Missing dependencies and local configuration

External skills are linked below and are obtained separately from their
maintainers. Held skills and roles are unavailable in this collection. If an
unavailable dependency is required for the current task, choose another task
or supply a reviewed equivalent and explicitly adapt the binding. Do not treat
a missing required dependency as satisfied.

Some mentions only mark a non-goal or request a portfolio-maintenance review
after changing a skill. They do not prevent ordinary use of an otherwise
self-contained task. The dependency inventory distinguishes these mentions
from role bindings; read the surrounding instructions to decide applicability.

The `git-workflow` skill excludes its author's personal defaults file. Before
using it, supply `skills/git-workflow/references/git-config.yaml` with your own
values, for example:

```yaml
github:
  username: YOUR_GITHUB_USERNAME
remote:
  default_branch: main
  remote_name: origin
```

Use your repository's actual branch and remote. The example is a configuration
shape, not an instruction to create an account or connect a remote.

## Dependencies

A role can be used only when every binding applicable to the task is
available. The tables below list declared role bindings, handoffs and detected
unavailable prose references. They are not a transitive dependency list;
follow each selected skill's conditional instructions as well.

### External role bindings

These bindings point to separately maintained skills. Source links record
the vendored revision's provenance; they do not claim tested compatibility
or install the dependency.

| Dependency | Used by published roles | Recorded source |
|---|---|---|
| `diagram-design` | [`dataviz-designer`](agents/dataviz-designer.md) | [source](https://github.com/tanerumit/diagram-design/tree/9030616/skills/diagram-design) |
| `docx` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/anthropics/skills/tree/1780c5e/skills/docx) |
| `markdown-mermaid-writing` | [`dataviz-designer`](agents/dataviz-designer.md), [`obsidian-specialist`](agents/obsidian-specialist.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/2d2065f/skills/markdown-mermaid-writing) |
| `markitdown` | [`obsidian-specialist`](agents/obsidian-specialist.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/2d2065f/skills/markitdown) |
| `obsidian-cli` | [`obsidian-specialist`](agents/obsidian-specialist.md) | [source](https://github.com/kepano/obsidian-skills/tree/3981277/plugins/obsidian/skills/obsidian-cli) |
| `obsidian-markdown` | [`obsidian-specialist`](agents/obsidian-specialist.md) | [source](https://github.com/kepano/obsidian-skills/tree/3981277/plugins/obsidian/skills/obsidian-markdown) |
| `pdf` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/anthropics/skills/tree/1780c5e/skills/pdf) |
| `plotly` | [`dataviz-designer`](agents/dataviz-designer.md) | [source](https://github.com/Microck/ordinary-claude-skills/tree/1056d29/skills_all/plotly) |
| `pptx` | [`presentation-designer`](agents/presentation-designer.md) | [source](https://github.com/anthropics/skills/tree/1780c5e/skills/pptx) |
| `r-oop` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/529de4f/.claude/skills/r-oop) |
| `r-performance` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/529de4f/.claude/skills/r-performance) |
| `rlang-patterns` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/529de4f/.claude/skills/rlang-patterns) |
| `theme-factory` | [`presentation-designer`](agents/presentation-designer.md) | [source](https://github.com/anthropics/skills/tree/1780c5e/skills/theme-factory) |
| `tidyverse-patterns` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/529de4f/.claude/skills/tidyverse-patterns) |
| `zarr-python` | [`geospatial-analyst`](agents/geospatial-analyst.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/2d2065f/skills/zarr-python) |

### Held artifacts

These skills and roles are not included here. A role is incomplete for a
task whose applicable binding or handoff appears below unless you supply a reviewed
equivalent and adapt the binding explicitly.

| Dependency | Referenced by | Availability |
|---|---|---|
| `academic-researcher` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`obsidian-specialist`](agents/obsidian-specialist.md), [`technical-writer`](agents/technical-writer.md) | Not included: held (it curates into this repo's `00-inbox/clips/` via brain Zotero scripts); named by the research and review roles as the exploratory-mapping lane |
| `agent-system` | named in published prose | Not included: held (it is this repo's manifest, theme, and activation wiring); named by the project and skill authoring skills as the wiring boundary they stop at |
| `analytical-dashboards` | [`dataviz-designer`](agents/dataviz-designer.md) | Not included: held (pending public-distribution review after localization); bound by dataviz-designer for portable HTML dashboards with embedded data |
| `artifact-auditor` | named in published prose | Not included: held (it runs this repo's `role-maintenance` scorer); named by role-design as the pre-activation audit step |
| `citation-management` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`technical-writer`](agents/technical-writer.md) | Not included: held (it drives this repo's Zotero helper scripts); bound by the four research-writing roles for bibliography work |
| `qgis` | [`dataviz-designer`](agents/dataviz-designer.md), [`geospatial-analyst`](agents/geospatial-analyst.md) | Not included: held (its lean-start lessons log is still growing from use); bound by geospatial-analyst for PyQGIS, Processing, and qgis_process work |
| `role-maintenance` | named in published prose | Not included: held (it scores this repo's role portfolio and writes `dashboards/`); named by role-design as its scoring counterpart |
| `skill-maintenance` | named in published prose | Not included: held (it scores this repo's skill portfolio and writes `dashboards/`); named across published skills as the scoring and maintenance counterpart to authoring |
| `source-fetching` | [`obsidian-specialist`](agents/obsidian-specialist.md) | Not included: held (it drives this repository's source intake helpers); bound by obsidian-specialist |
| `source-promotion` | [`obsidian-specialist`](agents/obsidian-specialist.md) | Not included: held (it is this repo's `00-inbox/clips/` -> `10-sources/` pipeline); named by obsidian-specialist as a non-goal boundary |
| `technical-researcher` | [`academic-reviewer`](agents/academic-reviewer.md), [`obsidian-specialist`](agents/obsidian-specialist.md) | Not included: held (its curation mode depends on Brain archive helpers); a research handoff for academic-reviewer |
| `tooling-engineer` | [`technical-writer`](agents/technical-writer.md) | Not included: held (it wires this repo's `config/ai/` runtime adapters); named by the engineering roles as the machine-facing tooling boundary |
| `wiki-author` | [`academic-writer`](agents/academic-writer.md), [`obsidian-specialist`](agents/obsidian-specialist.md), [`technical-writer`](agents/technical-writer.md) | Not included: held (it writes this repository's notes and wiki); a handoff from writing and vault-management roles |
| `zotero-library` | named in published prose | Not included: held (it drives this repository's Zotero write helpers and local authorization); bound by academic-researcher for library changes |
| `zotero-research` | [`academic-writer`](agents/academic-writer.md), [`obsidian-specialist`](agents/obsidian-specialist.md) | Not included: held (it uses shared infrastructure helpers and Brain evidence conventions); bound by research-writing and vault-management roles |

### Conditional maintenance references

These prose-only references concern maintaining or auditing artifacts. They usually do not apply when consuming a skill for its domain task, but remain required wherever the selected workflow explicitly calls for them.

| Reference | Mentioned by |
|---|---|

### Operational prose references

These names appear only in prose as scope boundaries or handoff advice. The referenced artifact is unavailable here; a workflow that reaches it needs an equivalent supplied by the user.

| Reference | Mentioned by |
|---|---|
| `agent-architect` | [`critical-thinker`](agents/critical-thinker.md), [`role-design`](skills/role-design/SKILL.md) |
| `frontend-designer` | [`data-visualization`](skills/data-visualization/SKILL.md), [`dataviz-designer`](agents/dataviz-designer.md) |
| `herdr-local` | [`agent-routing`](skills/agent-routing/SKILL.md) |

## How this repo is produced

These files are mirrored, not authored here. Each publish is one commit
covering every change since the last one, so the history is
publish-granularity rather than per-file. Pull requests are welcome as
discussion, but changes land upstream first.

Artifacts carry a `version:` field in their frontmatter with no matching
changelog: the upstream `HISTORY.md` rows cite issue IDs and workflow-run
paths that have no referent here, so they are deliberately not mirrored.

## Not mirrored

The personal Git defaults file is omitted; supply your own values as
described above. Private profile files are author-specific context and are
not part of the portable setup:

- `skills/git-workflow/references/git-config.yaml`
- `skills/role-design/references/brain-profile.md`
- `skills/skill-design/references/brain-profile.md`

`HISTORY.md` is excluded for every artifact, for the reason above.

## License

MIT — see `LICENSE`.
