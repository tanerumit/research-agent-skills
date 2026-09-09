# research-agent-skills

Agent skills and roles for research, scientific computing, and repository tooling. Mirrored from a private knowledge repository where they are authored; see "How this repo is produced" below.


## Contents

- `skills/` — 52 skills
- `agents/` — 21 roles

## Start here

These are Markdown instructions for researchers using a file-reading AI
assistant. Skills describe methods; roles define responsibilities and bind
skills for particular tasks. Start with one skill and keep its supporting
files together.

| Task | Entry point |
|---|---|
| Get feedback on a draft without rewriting it | [Writing feedback and revision](skills/writing-feedback-revision/SKILL.md) |
| Assess the evidence behind a scientific claim | [Claim evaluation](skills/claim-evaluation/SKILL.md) |
| Critique assumptions in a proposal or plan | [Critical thinker](agents/critical-thinker.md), with [claim evaluation](skills/claim-evaluation/SKILL.md) |

### Try a skill

Open this collection in an assistant that can read local files. Give it a
Markdown draft and an explicit task, for example:

```text
Read skills/writing-feedback-revision/SKILL.md and the supporting references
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
available. The tables below list declared role bindings and detected
unavailable prose references. They are not a transitive dependency list;
follow each selected skill's conditional instructions as well.

### External role bindings

These bindings point to separately maintained skills. Source links record
the vendored revision's provenance; they do not claim tested compatibility
or install the dependency.

| Dependency | Used by published roles | Recorded source |
|---|---|---|
| `cli` | [`cli-tool-designer`](agents/cli-tool-designer.md), [`r-developer`](agents/r-developer.md) | [source](https://github.com/posit-dev/skills/tree/3c7bf42/r-lib/cli) |
| `defuddle` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/kepano/obsidian-skills/tree/a1dc48e/skills/defuddle) |
| `docx` | [`academic-writer`](agents/academic-writer.md), [`policy-brief-writer`](agents/policy-brief-writer.md), [`research-proposal-writer`](agents/research-proposal-writer.md), [`systematic-reviewer`](agents/systematic-reviewer.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/anthropics/skills/tree/9d2f1ae/skills/docx) |
| `hook-development` | [`python-engineer`](agents/python-engineer.md) | [source](https://github.com/Galaxy-Dawn/claude-scholar/tree/2f7766f/skills/hook-development) |
| `json-canvas` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/kepano/obsidian-skills/tree/a1dc48e/skills/json-canvas) |
| `markdown-mermaid-writing` | [`api-documenter`](agents/api-documenter.md), [`dataviz-designer`](agents/dataviz-designer.md), [`obsidian-vault-manager`](agents/obsidian-vault-manager.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/fc0b9f6/skills/markdown-mermaid-writing) |
| `markitdown` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/fc0b9f6/skills/markitdown) |
| `obsidian-bases` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/kepano/obsidian-skills/tree/a1dc48e/skills/obsidian-bases) |
| `obsidian-cli` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/kepano/obsidian-skills/tree/a1dc48e/skills/obsidian-cli) |
| `obsidian-markdown` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | [source](https://github.com/kepano/obsidian-skills/tree/a1dc48e/skills/obsidian-markdown) |
| `pdf` | [`policy-brief-writer`](agents/policy-brief-writer.md), [`research-proposal-writer`](agents/research-proposal-writer.md), [`technical-writer`](agents/technical-writer.md) | [source](https://github.com/anthropics/skills/tree/9d2f1ae/skills/pdf) |
| `plotly` | [`dataviz-designer`](agents/dataviz-designer.md) | [source](https://github.com/Microck/ordinary-claude-skills/tree/1056d29/skills_all/plotly) |
| `pptx` | [`presentation-designer`](agents/presentation-designer.md) | [source](https://github.com/anthropics/skills/tree/9d2f1ae/skills/pptx) |
| `pyzotero` | [`systematic-reviewer`](agents/systematic-reviewer.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/fc0b9f6/skills/pyzotero) |
| `r-oop` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/eff3fe3/.claude/skills/r-oop) |
| `r-package-development` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/posit-dev/skills/tree/3c7bf42/r-lib/r-package-development) |
| `r-performance` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/eff3fe3/.claude/skills/r-performance) |
| `revealjs` | [`presentation-designer`](agents/presentation-designer.md) | [source](https://github.com/ryanbbrown/revealjs-skill/tree/d0ccd34/skills/revealjs) |
| `rlang-patterns` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/eff3fe3/.claude/skills/rlang-patterns) |
| `seaborn` | [`dataviz-designer`](agents/dataviz-designer.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/fc0b9f6/skills/seaborn) |
| `testing-r-packages` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/posit-dev/skills/tree/3c7bf42/r-lib/testing-r-packages) |
| `theme-factory` | [`presentation-designer`](agents/presentation-designer.md) | [source](https://github.com/anthropics/skills/tree/9d2f1ae/skills/theme-factory) |
| `tidyverse-patterns` | [`r-developer`](agents/r-developer.md) | [source](https://github.com/ab604/claude-code-r-skills/tree/eff3fe3/.claude/skills/tidyverse-patterns) |
| `zarr-python` | [`geospatial-data-analyst`](agents/geospatial-data-analyst.md) | [source](https://github.com/K-Dense-AI/scientific-agent-skills/tree/fc0b9f6/skills/zarr-python) |

### Held role bindings

These skills are not included here. A role is incomplete for a task whose
applicable binding appears below unless you supply a reviewed equivalent
and adapt the binding explicitly.

| Dependency | Used by published roles | Availability |
|---|---|---|
| `abcd-model` | [`model-builder`](agents/model-builder.md) | Not included: held (its backing-article pointers still need rewriting); bound by model-builder for monthly water-balance work |
| `brain-source-promotion` | [`obsidian-vault-manager`](agents/obsidian-vault-manager.md) | Not included: held (it is this repo's `_raw/` -> `sources/` pipeline); named by obsidian-vault-manager as a non-goal boundary |
| `citation-management` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`research-proposal-writer`](agents/research-proposal-writer.md), [`systematic-reviewer`](agents/systematic-reviewer.md) | Not included: held (it drives this repo's Zotero helper scripts); bound by the four research-writing roles for bibliography work |

### Conditional maintenance references

These prose-only references concern maintaining or auditing artifacts. They usually do not apply when consuming a skill for its domain task, but remain required wherever the selected workflow explicitly calls for them.

| Reference | Mentioned by |
|---|---|
| `brain-agent-system` | [`agent-routing`](skills/agent-routing/SKILL.md), [`bug-diagnosis`](skills/bug-diagnosis/SKILL.md), [`claim-evaluation`](skills/claim-evaluation/SKILL.md), [`design-review-loop`](skills/design-review-loop/SKILL.md), [`obsidian-dashboards`](skills/obsidian-dashboards/SKILL.md), [`project-reference-docs`](skills/project-reference-docs/SKILL.md), [`project-system`](skills/project-system/SKILL.md), [`python-plotting`](skills/python-plotting/SKILL.md), [`scientific-exploration`](skills/scientific-exploration/SKILL.md), [`scientific-slides`](skills/scientific-slides/SKILL.md), [`scientific-writing`](skills/scientific-writing/SKILL.md), [`workflow-driver`](skills/workflow-driver/SKILL.md) |
| `role-auditor` | [`critical-thinker`](agents/critical-thinker.md) |
| `role-maintenance` | [`agent-routing`](skills/agent-routing/SKILL.md), [`critical-thinker`](agents/critical-thinker.md), [`role-design`](skills/role-design/SKILL.md), [`workflow-driver`](skills/workflow-driver/SKILL.md) |
| `skill-maintenance` | [`bug-diagnosis`](skills/bug-diagnosis/SKILL.md), [`cartographic-figures`](skills/cartographic-figures/SKILL.md), [`claim-evaluation`](skills/claim-evaluation/SKILL.md), [`climate-stress-testing`](skills/climate-stress-testing/SKILL.md), [`console-formatting`](skills/console-formatting/SKILL.md), [`data-visualization`](skills/data-visualization/SKILL.md), [`design-audit`](skills/design-audit/SKILL.md), [`design-document`](skills/design-document/SKILL.md), [`design-review-loop`](skills/design-review-loop/SKILL.md), [`design-scoping`](skills/design-scoping/SKILL.md), [`excalidraw`](skills/excalidraw/SKILL.md), [`hydro-indicators`](skills/hydro-indicators/SKILL.md), [`hydromt-wflow`](skills/hydromt-wflow/SKILL.md), [`literature-review`](skills/literature-review/SKILL.md), [`pixi-env`](skills/pixi-env/SKILL.md), [`project-reference-docs`](skills/project-reference-docs/SKILL.md), [`project-system`](skills/project-system/SKILL.md), [`python-plotting`](skills/python-plotting/SKILL.md), [`quarto`](skills/quarto/SKILL.md), [`scientific-exploration`](skills/scientific-exploration/SKILL.md), [`scientific-slides`](skills/scientific-slides/SKILL.md), [`scientific-writing`](skills/scientific-writing/SKILL.md), [`skill-design`](skills/skill-design/SKILL.md), [`technical-readme`](skills/technical-readme/SKILL.md), [`testing-policy`](skills/testing-policy/SKILL.md), [`tutorial-authoring`](skills/tutorial-authoring/SKILL.md), [`workflow-driver`](skills/workflow-driver/SKILL.md), [`writing-feedback-revision`](skills/writing-feedback-revision/SKILL.md) |

### Operational prose references

These names appear only in prose as scope boundaries or handoff advice. The referenced artifact is unavailable here; a workflow that reaches it needs an equivalent supplied by the user.

| Reference | Mentioned by |
|---|---|
| `academic-researcher` | [`academic-reviewer`](agents/academic-reviewer.md), [`academic-writer`](agents/academic-writer.md), [`research-proposal-writer`](agents/research-proposal-writer.md), [`systematic-reviewer`](agents/systematic-reviewer.md) |
| `tooling-engineer` | [`python-engineer`](agents/python-engineer.md) |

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
