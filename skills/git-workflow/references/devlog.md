# DEVLOG lifecycle

Conditional branch-local fallback when no existing authoritative task or handoff record can carry resume state. See `devlog-template.md` for a compact starting point and `branching.md` for the create-or-skip decision.

If needed, `DEVLOG.md` lives at the repo root on the feature branch, including when its checkout is under `.worktrees/`. Do not create a duplicate worktree copy or record machine-specific paths. Reconcile its human-facing state with Git and session records; it does not replace managed claims or locks.

Keep **Resume here** current and short: objective, state, one next action, and material blocker. Record settled decisions and exact validation when needed. Avoid session counts and a duplicate timeline. If the file disagrees with Git, commits, or artifacts, reconcile it before editing code.

- First qualifying session: create DEVLOG.md only if no suitable existing record serves; fill current state and completion criteria.
- Subsequent start: read resume state, then reconcile Git and artifacts.
- Session end: refresh material state and validation; commit an eligible update with the branch checkpoint.
- Completion: promote lasting decisions or limits; remove the fallback with branch completion.
- Abandonment: preserve the branch and record until deletion is authorized.
