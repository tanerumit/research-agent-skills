# DEVLOG Template

Load this file only when creating a new DEVLOG.md on a feature branch for the first time.

## Template
Copy this exactly as the starting content of `DEVLOG.md` at the repo root.

```markdown
# DEVLOG: <branch-name>

**Timeline:**
- YYYY-MM-DD HH:MM → Started

## Objective
<What this branch is trying to achieve, in plain language>

## Pass Criteria
<Explicit conditions that must be met for the task to be considered done>

## Sessions

### YYYY-MM-DD
**Done:**
-

**Pending:**
-

**Issues / Notes:**
-
```

## Timeline format
Add one line per session under `**Timeline:**`, always with date and time.

| Status | When to use | Appears |
|---|---|---|
| `Started` | When DEVLOG is first created | Exactly once |
| `In Progress (session N)` | At the end of every subsequent session | Once per session |
| `Completed` | When the branch merges successfully into the trunk | Exactly once |
| `Abandoned` | On explicit user request only | Exactly once |

Example of a fully populated timeline:
```
- 2026-04-01 09:15 → Started
- 2026-04-01 14:32 → In Progress (session 1)
- 2026-04-02 10:05 → In Progress (session 2)
- 2026-04-03 08:45 → Completed
```