# Landing: the backup checkpoint and push gates

Load when explicit `auto_push: true` makes an attended trunk checkpoint applicable, or before a requested push. The checkpoint is opt-in backup under standing owner authority, never publishing; merging is separate (`landing-merge.md`).

## The backup checkpoint


With `auto_push: true`, evaluate **once per task, at completion** — never after individual commits. A keep-local instruction excludes this task.

```bash
git log <trunk>@{upstream}..<trunk> --format=%cI | tail -1   # oldest unpushed; empty ⇒ in sync
```

Push the trunk when the oldest unpushed commit is **≥ 24h** old (primary — the daily backup) or **≥ 25** commits are unpushed (anomaly backstop — "nothing has been pushed in a long time", not a cadence). If neither fires, do not push and do not mention it; when one does, the push is one line in the task's outcome, not an announcement. Hold (and report why) when the remote is unavailable, the user is offline, or the user asked to keep it local. `@{upstream}` errors with `no upstream configured` in the local-only-Git case, which skips pushing altogether.

The age and count thresholds bound when an authorized backup is attempted; they do not guarantee a recovery window if a task, remote, or session is unavailable.

### The four limits, in full

The checkpoint is a **backup** mechanism, not a publishing one:

- **Trunk only.** Branches follow the local-by-default rule; a branch reaches `origin` only when the user asks.
- **Only the integration owner pushes.** Under concurrency, other sessions land their work and report; two sessions auto-pushing the same trunk race each other (see **Assign one integration owner** in `parallel-landing.md`).
- **Attended sessions only.** A scheduled or unattended run never auto-pushes — it commits and reports, so unreviewed automated work never reaches `origin` without a human in the loop.
- **Solo, unshared trunks only.** Where a push is *visible to other people* — a public repo, other contributors, a protected or reviewed trunk, or a remote that triggers CI or a deploy — pushing is a publishing act, not a backup: treat it as `auto_push: false` and surface a suggestion instead.

### Detecting a shared trunk

Use repository visibility, protection, CI/deploy wiring, and known collaborators to classify the destination. Multiple committer addresses can prompt inquiry, but bot authorship or history alone does not prove external sharing:

```bash
git log -50 --format=%ae <trunk> | sort -u   # heuristic only
```

If destination, exposure, or authority is unresolved, hold the push and ask. Do not re-ask settled authorization unless those conditions materially change.

### Why age, not merges

**A merge landing is deliberately NOT a trigger.** Where every task lands via a merge — any repo under `worktree_policy: always` — "push after a merge" degenerates into a push per task; a single busy session can land seven. Age subsumes it at a fraction of the noise. The age check is local; no fetch is needed to *decide*, only to execute.

## What a push must re-verify

A push runs the repository's explicitly declared push checks and installed push hooks. When no push check is declared, do not invent one from branch size, file count, or the fact that commits are unpushed. Implementation and integration verification still apply before readiness.

For a declared push check, inspect the outgoing changes and applicable existing evidence. Unpushed content may already be verified:

```bash
git diff --name-only <trunk>@{upstream}..<trunk>   # the outgoing surface
```

For that declared check, take the first row that holds:

| Unpushed delta | Push owes |
|---|---|
| The gate already passed on a commit whose diff to the trunk tip is empty or touches only push-exempt paths — typically the candidate just landed through `landing-merge.md`, followed by board-closure commits (`git diff --name-only <tested-commit> <trunk>`) | Nothing more. Do not rerun the same gate on content it already covered. |
| Every path matches the repository's declared push-exempt list | Only the push hooks. |
| Anything else | The push gate on the trunk tip. A surface-keyed escalation (a heavier tier for a shared module, a contract, a runner) applies only when the delta itself touches that surface. |

Where CI is an applicable required gate, do not assume an unread or red run passed. A local-only or no-CI repository has no invented CI-read requirement.

If a declared check has path exemptions, list only paths its test tree does not read. Unlisted paths remain subject to that check; absence of an exemption list does not create a new gate. Classify actual behavior and consumers, not the commit's label. `testing-policy` governs evidence reuse after follow-up edits; an ordinary new commit or merge identity alone does not invalidate passing checks.

When CI cancels a superseded run on re-push, the latest run covers the whole tree. Read that one instead of tracking a result per push.
