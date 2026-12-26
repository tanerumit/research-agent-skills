# DEVLOG fallback template

Load only when creating a branch-local `DEVLOG.md` because no existing project task or handoff record can serve its reader. Adapt the fields to the real need; do not add empty sections, a session count, or a timeline by default.

```markdown
# <branch purpose>

## Resume here

- Outcome: <one sentence>
- State: <what Git and artifacts show>
- Next action: <one concrete action>
- Blocker or decision: <only if unresolved>

## Evidence to carry forward

- <settled decision, relevant artifact, or exact check and result>
```

Keep machine-specific paths and managed claim or lock state out of this file. At completion, promote lasting evidence and remove the fallback with the task branch; do not create another copy for closure.
