# Landing: the backup checkpoint

Load when deciding whether a trunk push fires at task completion. This is a backup mechanism, never a publishing one; the merge procedure is separate (`landing-merge.md`).

## The backup checkpoint


Evaluated **once per task, at completion** — never after individual commits:

```bash
git log <trunk>@{upstream}..<trunk> --format=%cI | tail -1   # oldest unpushed; empty ⇒ in sync
```

Push the trunk when the oldest unpushed commit is **≥ 24h** old (primary — the daily backup) or **≥ 25** commits are unpushed (anomaly backstop — "nothing has been pushed in a long time", not a cadence). If neither fires, do not push and do not mention it; when one does, the push is one line in the task's outcome, not an announcement. Hold (and report why) when the remote is unavailable, the user is offline, or the user asked to keep it local. `@{upstream}` errors with `no upstream configured` in the local-only-Git case, which skips pushing altogether.

Off-machine backup being automatic means a machine loss should never cost more than about a day. It does **not** mean "push every commit," and it never widens what the agent commits. The trade-off is a single dial: tune the age bound per repo (4–8h caps the loss window tighter) and nothing else in the model changes.

### The four limits, in full

The checkpoint is a **backup** mechanism, not a publishing one:

- **Trunk only.** Branches follow the local-by-default rule; a branch reaches `origin` only when the user asks.
- **Only the integration owner pushes.** Under concurrency, other sessions land their work and report; two sessions auto-pushing the same trunk race each other (see **Assign one integration owner** in `parallel-landing.md`).
- **Attended sessions only.** A scheduled or unattended run never auto-pushes — it commits and reports, so unreviewed automated work never reaches `origin` without a human in the loop.
- **Solo, unshared trunks only.** Where a push is *visible to other people* — a public repo, other contributors, a protected or reviewed trunk, or a remote that triggers CI or a deploy — pushing is a publishing act, not a backup: treat it as `auto_push: false` and surface a suggestion instead.

### Detecting a shared trunk

Suspect a shared trunk when recent history has more than one committer, and confirm before relying on the default:

```bash
git log -50 --format=%ae <trunk> | sort -u   # >1 address ⇒ shared; ask before auto-pushing
```

This is a heuristic — it cannot see repo visibility, branch protection, or CI wiring. On the first auto-push in an unfamiliar repo, say what will happen and confirm; afterwards it is routine. When in doubt, suggest rather than push.

### Why age, not merges

**A merge landing is deliberately NOT a trigger.** Where every task lands via a merge — any repo under `worktree_policy: always` — "push after a merge" degenerates into a push per task; a single busy session can land seven. Age subsumes it at a fraction of the noise. The age check is local; no fetch is needed to *decide*, only to execute.
