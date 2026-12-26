# Skill and role improvement guidance

Use this reference when authoring an improvement loop in agent instructions. Prefer one inherited rule. Add a repository-specific rule only when it changes the expected behavior or identifies a different canonical owner.

## Recommended text

For an instruction chain without an improvement loop, adapt this short rule:

```markdown
## Skill & role self-improvement

During work, notice reusable gaps in loaded or clearly relevant skills and roles.
Before the final response, check whether the task exposed a concrete improvement.
When it did, propose the target, observed evidence, specific change, and future
reuse. Ask whether to apply it unless already authorized. If no worthwhile candidate
exists, omit the section.
Finish the requested task first unless incorrect guidance blocks correctness.
Check existing guidance, keep local conventions local, and use the relevant
authoring workflow on canonical owned sources. Verify runtime adoption in a fresh session.
```

Place the rule near workflow guidance, not under References. Omit it when the repository does not use skills or roles, or inherited instructions already provide the loop. Keep the diagnostic detail below in this reference rather than copying it into every instruction file.

## Notice during work; assess before reporting

Look for concrete evidence from the task:

- User corrections or repeated clarification.
- Missing or ambiguous guidance that changed the outcome.
- Unnecessary steps caused by existing instructions.
- A skill that should have loaded but did not.
- Conflicting or duplicated guidance.

Before the final response, assess whether any observation warrants a proposal. Do not manufacture a candidate or report that none were found.

For long-running work, retain a candidate in an existing task record only when needed for continuity. Do not create a separate improvement log by default.

## Diagnose before proposing

Read the relevant guidance and check adjacent ownership.

Distinguish:

- Missing or incorrect content: propose a bounded content change.
- Existing guidance not followed: identify why; do not simply repeat the rule.
- Guidance not loaded: inspect its trigger or activation path.
- Repo-local preference or temporary state: keep it in the project.

Prefer clarification, removal, or consolidation when these solve the problem. Add a rule, example, or checklist only when it supplies missing guidance.

A candidate should have observed evidence, a specific proposed change, and plausible value in future tasks within the skill's intended scope. One clear failure can justify a proposal; repeated observations strengthen the case.

## Present a reviewable proposal

Finish the requested task first unless the guidance blocks correctness. Report only the strongest actionable candidates, using:

```markdown
**Skill improvement — `<skill-or-role-name>`**

- Observed: <task evidence>.
- Proposed: <specific change and target section>.
- Reuse: <future value and why existing guidance does not cover it>.

Apply this change?
```

Use “Role improvement” for a role. Ask whether to apply the proposal when approval is still needed. For multiple candidates, number them and ask which to apply. Honor existing authorization; do not ask again for approved changes.

## Apply and verify

Use the relevant skill or role authoring workflow. Edit canonical owned sources; handle vendored guidance through its owning update process. Keep the change bounded and reconcile affected references.

Distinguish file verification from runtime adoption. Check the latter in a fresh session before claiming the behavior has improved.
