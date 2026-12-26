# Repository readiness for agentic work

Assess repository setup for agentic work, not code quality, security certification, or scientific validity. Run on request, when setup uncertainty blocks work, or to close new-project setup/template adoption (`scaffolding.md` § Readiness check); do not require it at every session entry.

## Establish the applicable baseline

Infer workload, languages, agent runtimes, and concurrent writers from the request and repository. State assumptions; ask only when a missing choice changes the verdict or repair.

Read instructions, README development commands, configuration, and hidden setup files. Resolve links and owning repositories before judging absence or editing. Inventory inspected surfaces, unavailable evidence, and excluded scopes.

Authority order: user decisions, applicable repository/inherited instructions, selected workflow configuration, then scaffold defaults. For new-repository comparisons, read `scaffolding.md` and the applicable live `template/` files; do not duplicate their defaults as a second standard. Templates inform comparison, not migration authority or correctness. Keep coherent local exceptions.

Flag missing `.copier-answers.yml`: `copier update` cannot track the template. Infer `project_type` from the tree: `r-package` for DESCRIPTION/R (with `with_python` for a parallel Python package), `python-package` for installable src-layout Python, and `analysis` for non-package work with its actual languages (possibly none). For adoption, render inferred answers in scratch, diff against the repository, port wanted files, and commit those answers without absolute `_src_path`. Unused-type leftovers, such as `python/` containing only `__pycache__`, are drift to remove under scoped repair authority.

## Live checklist

Write a live checklist from `assets/readiness-checklist.md` when the run closes a new setup or template adoption, will make repairs, is likely to span sessions, or the user asks for a record. Otherwise report in the conversation, using the same areas and console format below.

While the audit and its repairs run, keep the file in the audited repository's existing task or declared working-review home, otherwise in `layout.md`'s scratch location. Match the inspection areas below and update after each area so an interruption leaves usable state. Once frozen, keep it only when a future reader needs it — open repairs, a setup record, or a later audit that will supersede it — and move it to the project's validation-record home (`dev/records/validation/` under the layout grammar). Never put it in `dev/reference/`, or create a reviews directory or board item to house it.

Mirror progress in the console: start with the checklist path when one is written, then the area headings; after each area, print its heading and one line per check, shortening checklist wording as needed:

```text
Git and concurrent work
  ✓ Root, branch, HEAD, index, worktrees — clean master at 05ea5e3
  ⚠ Remote — needed for backup; origin missing (material weakness)
  – Line endings — n/a: no churn observed
```

Use `✓` passed, `⚠` finding, `✗` blocker, `–` not applicable, and `?` unverified, with a short evidence clause. Report each landed repair likewise; finish with verdict and glyph counts. Detail stays in the file.

Keep the checklist live through repairs, then freeze it. Same-day reruns update it; later audits use a new dated file with `Supersedes:`, carrying open repairs and reopened checks without editing the old audit.

An audit authorizes inspection and, where the conditions above hold, checklist writing only; commit under repository Git policy. An explicit request to improve/prepare the repository also authorizes scoped reversible repairs without another blanket approval. Preserve gates for destructive changes, broader permissions, publishing, and operations outside authorized repositories.

## Inspection areas

Check every area's applicability and explain omissions; absence alone is not failure. Owner tools and skills supply mechanics; this reference owns the combined readiness judgment.

### Instructions and ownership

- Check instruction discovery for each intended runtime, inherited/local precedence, conflicting rules, stale commands, broken references, and excessive loading. Use `AGENTS.md` as the sole project instruction file. Route legacy migration and runtime discovery checks through `project-instructions`.
- Identify authored configuration, generated projections, external links, and machine-local settings. Verify tracked ownership with Git in the resolved owner. A file's presence or location under a repository does not establish ownership.
- Confirm important boundaries are actionable: protected inputs, generated files, public interfaces, verification requirements, and authorized side effects.

### Roles, skills, and activation

- Compare intended tasks with the selected role/skill inventory and actual runtime discovery. Check missing or duplicate registrations, dead links, stale generated profiles, unavailable dependencies, and required role bindings.
- Distinguish explicit activation, promoting bindings, and conditional bindings. A conditional skill absent from the project catalog is not a defect if it resolves through the supported loader. Do not activate the full inventory to close a gap.
- For Brain-enabled repositories, use `agent-system` and the project-scoped status check. Trace clone-to-activation prerequisites and the canonical manifest through each intended runtime. Do not run a workspace-wide refresh to repair one repository. Non-Brain repositories need no Brain manifest or commands.
- Check that child roles inherit or narrow the intended permissions, and that delegation and concurrent writing have an explicit ownership/isolation contract. Use `agent-routing` for actual dispatch, not as a reason to spawn an audit team.

### Hooks and permissions

- Inspect runtime hooks and Git hooks separately. Establish the effective local, project, inherited, and managed configuration; configured and enforced are different claims. Note layers the current session cannot inspect.
- Trace each applicable hook from its authored source through generated registration to the script and interpreter. Check event coverage, path resolution from a fresh shell, working-directory assumptions, exit handling, and platform compatibility. A checked-in hook is inactive if its runtime registration or Git hooks path is wrong.
- Compare read/write roots, command permissions, network access, approval behavior, and child-agent restrictions with the intended work. Inspect only needed fields; redact credentials, private endpoints, and personal settings from output.
- Missing hooks are a blocker only when the selected workflow relies on their enforcement. Otherwise describe the instruction-only limitation and the practical value of adding enforcement. Do not install hooks merely to silence a warning.
- Use the relevant runtime configuration owner for repairs. Never widen permissions, disable guards, or run an unreviewed hook to obtain a green result. Prefer existing harmless tests or isolated fixtures; avoid destructive or publishing probes.

### Git and concurrent work

- Resolve the repository root, current branch/HEAD, trunk, staged and unstaged work, untracked files, active worktrees, and applicable `.git-workflow.yml`. Attribute existing changes and detect movement during the audit before writing or committing.
- Use `git-workflow` to assess the selected mode, branch/worktree policy, managed session state when applicable, integration ownership, commit gates, and push rules. A dirty tree or missing explicit mode file is not automatically a blocker; ambiguous overlapping edits or incompatible writer isolation can be.
- Check local hook activation and portable setup instructions to the extent the intended work needs them. Do not fetch, push, normalize the tree, stash, or reset as an audit step.
- Ask the user whether the workload needs a remote (backup, sharing, CI, or collaboration) unless instructions or the request already settle it. Local-only work does not require one. When a remote is needed, confirm `origin` and branch tracking, then confirm the remote exists and is reachable with a read-only probe (`gh repo view <owner>/<name>` or `git ls-remote`). A missing or unreachable remote is a material weakness, or a blocker when the workflow depends on pushing. For a new repository, also check whether the intended remote name is already taken. When the user says a remote is needed and none exists or is linked, set it up through `git-workflow`'s `references/repo-setup.md` (create, or link an existing repository). Creating a remote or pushing publishes content: confirm name, owner, and visibility first, then verify with the same read-only probe.
- Inspect line-ending/encoding conventions and effective Git attributes when churn obscures real changes. Propose a separate normalization change if needed; do not bury it inside setup repairs.

### Ignore rules, packaging, and disposable state

- Check effective ignore behavior, not just `.gitignore` text. Include local excludes and global rules. Probe both excluded outputs and files that must remain visible: manifests, portable config, hook sources, sanitized environment examples, and stack-appropriate dependency locks. Ignoring a tracked file does not untrack it.
- Keep secrets, local environments, caches, generated runtime projections, logs, scratch output, and machine-specific paths out of unintended commits. Broad rules must not hide authored configuration or required reproducibility inputs.
- Check package/build/distribution exclusions separately from Git ignores. Agent configuration and scratch data should not leak into release artifacts; exclusions must preserve package source, tests, documentation, and required data.
- Follow `disposable-state.md` for scratch placement, retention, and cleanup. Missing ignore rules do not authorize deletion; inspect links and ownership first.

### Environment, verification, and handoff

- Confirm interpreter/tool availability and documented setup, dependency declarations, and relevant locks. Distinguish environment warnings from failed checks. Apply `scientific-workflows` when reproducibility matters; do not add a lock system just because another scaffold uses one.
- Read verification commands and their configured consumers before execution. Use `testing-policy` to select safe evidence for intended work and preserve mandatory gates. Record existing failures separately from repair-induced failures, including command, candidate, completion, and actual result; exit zero alone may hide failures.
- Inspect CI, format/lint config, editor/task commands, metadata/license references, and generated-artifact rules when they affect the intended work. A working local workflow need not acquire CI, a task runner, or editor configuration to pass.
- Confirm durable handoff and task tracking only where needed. Use existing project conventions and `todo-board` if installed. A board, `dev/` tree, or formal report is optional; ordinary readiness findings can remain in conversation.

## Findings and readiness decision

For each finding, give evidence, requirement, consequence, smallest repair, owner, and verification. Separate severity from evidence state:

- **Blocker:** unsafe to proceed or a required gate is unmet, e.g. overlapping writers or an inactive guard.
- **Material weakness:** work can proceed with limits, but repair is warranted, e.g. hidden machine dependencies.
- **Optional improvement:** another workload/preference could benefit; no current violation requires change.

Label evidence observed, inspected, inferred, or unverified. Unknown required evidence prevents a readiness claim without proving a defect. Do not let percentage scores hide blockers behind cosmetic passes.

Conclude **ready**, **ready with limits**, **blocked**, or **not yet verified** for the named workload and runtimes, with limits and next action. Separate agent setup from package/analysis readiness: functional setup can still require test repairs before feature work or integration.

## Scoped repair and recheck

Group fixes by owning repository and authority. Reuse existing owners: `project-instructions` for instruction prose, `git-workflow` for Git changes, `agent-system` for Brain activation, and the relevant runtime configuration capability for hooks/permissions. Consult `migration.md` before structural changes. If an owner capability is unavailable, report the gap and use documented local checks; do not invent a command or silently weaken a gate.

Make the smallest reviewable changes in the selected work location. Preserve unrelated edits and do not overwrite an existing repository with the new-project template. Do not edit external skill/role bodies through activation links.

Recheck changed behavior and affected consumers. Refresh only projections whose inputs changed. Verify discovery in a fresh session before claiming runtime adoption; file inspection and a passing activation check alone do not establish that claim.

Report the scoped verdict, repaired findings, remaining risks, exact checks and results, changed/deleted files, commit status, and the checklist path when one was written. A retained checklist is the record; do not add a separate report.
