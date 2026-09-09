# DEVLOG lifecycle

Per-event rules for `DEVLOG.md` on a multi-session feature branch. Load when creating, re-entering, finalizing, completing, or abandoning a tracked branch. See `references/devlog-template.md` for the file skeleton, and the SKILL "DEVLOG" section for the create-or-skip decision.

`DEVLOG.md` lives at the repo root, on the feature branch only, created before code changes in the first qualifying session.

| Event | Action |
|---|---|
| First qualifying session | Create DEVLOG.md; fill Objective and Pass Criteria; add a `Started` timeline entry and one `### YYYY-MM-DD` session block. |
| Subsequent session starts | Read it to orient. Do not recreate or overwrite. |
| Session ends | Finalize the session block (Done, Pending, Issues/Notes); add an `In Progress (session N)` timeline entry. One block per session. |
| Task completes and merges | Set status `Completed`; carry any notes worth keeping into the final report and the commit body; delete DEVLOG.md as part of the merge commit. |
| Task abandoned | Set status `Abandoned`; leave DEVLOG.md on the branch; do not delete the branch without explicit confirmation. |
