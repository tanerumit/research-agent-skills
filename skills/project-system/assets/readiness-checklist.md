# Live repository-readiness checklist

Scope: <intended workload, runtimes inspected, concurrency assumption>.
Verdict: **<ready | ready with limits | blocked | not yet verified>**. <One-line limit or next action.>
Audit date: <YYYY-MM-DD>. Supersedes: <previous audit file, or none>.

Follow `project-system`'s `references/repo-readiness.md` inspection procedure. Update this list in place
while this audit's repairs proceed; a later audit supersedes it with a new dated file. `[x]` with strikethrough means the named check or repair is complete; inspection
completion does not imply that its findings have been repaired. Reopen checks when relevant inputs change.
Mark an inapplicable check `[x] ~~…~~ n/a:` with the reason.

## Inspection

### Baseline and authority

- [ ] Establish the intended workload, runtimes, and concurrency assumptions.
- [ ] Read applicable instructions and compare the live scaffold where relevant.
- [ ] Inventory setup files, link targets, and inspection limits.

### Instructions and ownership

- [ ] Check instruction discovery, precedence, contradictions, references, and loading size.
- [ ] Distinguish authored configuration, projections, links, and machine-local settings.
- [ ] Confirm protected inputs, generated files, public interfaces, checks, and side-effect boundaries.

### Roles, skills, and activation

- [ ] Compare intended work with role/skill selection and inspect registrations and profiles.
- [ ] Distinguish explicit activation, promoting bindings, and conditional bindings.
- [ ] Trace project activation prerequisites through the intended runtimes.
- [ ] Check child permissions, delegation boundaries, and concurrent-writer ownership.

### Hooks and permissions

- [ ] Inspect project, inherited runtime, and Git hook registration separately.
- [ ] Trace registered hooks to their canonical scripts, interpreter, and event configuration.
- [ ] Compare permissions and approval settings with the intended work.
- [ ] Determine whether missing enforcement hooks block the selected workflow.
- [ ] Check that the audit and repair approach preserves guards and permission boundaries.

### Git and concurrent work

- [ ] Resolve root, branch, HEAD, index, working changes, and worktrees.
- [ ] Assess workflow mode, isolation, integration ownership, and commit/push rules.
- [ ] Check clone-local hooks and setup instructions.
- [ ] Ask whether the workload needs a remote; if so, verify `origin`, tracking, and remote existence.
- [ ] Inspect effective line-ending and encoding conventions.

### Ignore rules, packaging, and disposable state

- [ ] Probe effective ignores for generated/local output and required authored files.
- [ ] Check secret exclusions, caches, machine-specific files, and reproducibility inputs.
- [ ] Check build exclusions independently of Git ignores.
- [ ] Inspect scratch ownership and clean completed audit probes.

### Environment, verification, and handoff

- [ ] Confirm interpreter/tools, dependency declarations, and environment reproducibility.
- [ ] Read verification commands and establish the attributable baseline.
- [ ] Inspect lint/editor/task configuration, metadata, license, and generated-artifact rules.
- [ ] Determine the minimum durable tracking/handoff surface.

## Repairs and decisions

<!-- One item per finding: severity, smallest repair, owner, and verification. -->

## Check evidence

<!-- Exact commands and results; label evidence observed, inspected, inferred, or unverified. -->
