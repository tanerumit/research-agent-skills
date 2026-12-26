# Disposable workspace state

Load for a scratch audit, cleanup request, task closure with disposable leftovers, or archiving or deleting a whole project folder. Follow inherited instructions for placement and deletion authority; `layout.md` owns file placement. This procedure adds no permission to delete and requires no separate retention database. Everything under `.tmp/` is disposable and may be removed under established cleanup authority. Durable evidence and important material belong outside `.tmp/`; age does not confer deletion authority.

## Choose cleanup depth

For known scratch created by the current task, identify exact target paths and their purpose. Check boundaries, links, active writers, retention, and deletion authority, then remove completed scratch and verify the targets are gone. Do not inventory the whole scratch tree or compute counts, sizes, and ages merely to clean those known paths.

For a broad cleanup request, uncertain ownership, or unreadable leftovers, inventory and classify before choosing targets. Use counts, logical bytes, and modification times when they help estimate scope or communicate uncertainty.

## Broad inventory

Resolve the current worktree and requested cleanup root. Inspect links and junctions before traversal; list their targets separately without descending into them. Never follow a link to inventory or delete shared state as part of a local cleanup. Check effective Git ignore rules, including nested rules and local excludes: an ignored path can still contain tracked files or valuable untracked work.

When useful, report file counts, logical byte sizes, and latest modification times by immediate child or purpose. Do not double-count overlapping roots. Logical sizes do not prove space recoverable from hardlinks or compressed files. Report unreadable paths and incomplete totals explicitly; do not treat them as empty. Summarize large listings and state any omitted coverage.

## Classify and review retention

Use contents, producers, consumers, task evidence, and run status to classify each candidate:

| Class | Action |
|---|---|
| Completed scratch | Preserve needed results, then propose removal. |
| Active or unresolved scratch | Retain with a task, reason, and release condition. |
| Disposable tool state | Check tool lifecycle and active users before proposing cleanup. |
| Required evidence | Preserve and verify its durable destination before cleanup. |
| Unknown or unreadable content | Report uncertainty; retain until classified. |

Keep environments, source data, required fixtures, baselines, credentials, and production run outputs outside routine scratch cleanup. An explicit audit may classify them, but scratch rules do not establish that they are disposable. Git branch/worktree removal and destructive Git commands belong to `git-workflow`; board-note closure belongs to `todo-board`.

Age and filenames suggest candidates; neither proves completion or deletion safety. Check whether a process or another session still uses the target. Preserve verification logs until the owning acceptance or landing requirement is satisfied, or retain the required evidence in an approved durable home. Confirm saved evidence is readable and sufficient for its consumer before removing the original. Never cite a path inside a producer-pruned root (below) from durable evidence; copy the needed artifact to the evidence home first.

Record retention in an existing task note, evidence record, or session handoff. For routine one-session work, the conversation suffices. State the purpose/task, reason, and event that permits removal; do not introduce an extra registry or save every scratch file merely because it exists.

## Bound per-run roots at their producer

A tool that creates a fresh root per invocation, such as unique test-temporary roots, run logs, or profiling and render outputs, must bound its own retention: no later manual cleanup reliably catches it. When adding or reviewing such a producer:

- Prune when creating a root, inside the producer, limited to its own name pattern under its own parent. Prune only from the invocation that owns the parent, never from workers handed an explicit root, and leave explicitly user-supplied roots alone.
- Prefer an age window to a keep-last-N count when concurrent invocations share the parent: a count can delete a live run, while a window longer than any plausible run cannot. Document the window where users look for the outputs.
- Skip links and junctions, tolerate entries that cannot be removed, and never remove the parent.

Producer-owned bounds and the explicitly adopted maintenance policy below are the sanctioned automatic age-based deletion paths. Agents do not run ad-hoc age-based sweeps; an unbounded producer found during an audit is a defect to report or fix at the source.

## Adopted repository maintenance

An owner may explicitly authorize a scheduled age-based sweep for declared scratch roots in one repository. Record adoption, minimum age (at least seven days), protected tool state, schedule and owning command in that repository. Adoption does not extend to another repository merely because this shared skill updates.

The command defaults to a dry-run listing of paths and logical sizes. It never removes scratch containers, follows links or junctions, or deletes tracked content. Protect active-task scratch and configured tool state; retain unreadable, linked or recently changed units. Check creation/change times as well as modification times so newly copied old files survive. Revalidate containment, links, tracking and metadata immediately before deletion; skip changed units and report partial failures honestly. Serialize apply runs with a held lock, and save the result outside disposable roots. Do not force permissions or ownership to finish a sweep.

Review the first dry run and retain its acceptance evidence before scheduling the adopted command. Later unattended runs need no per-run approval within that recorded authority. Changes to roots, protected state, age or adoption are scope decisions; a scheduled run cannot widen its own policy.

## Archive or remove a project folder

An activated project can hold junctions or symbolic links to live shared skills and roles. Some delete tools, file managers and sync clients follow them and empty the live target.

1. List every link in the folder, including hidden agent folders such as `.claude/` and `.agents/`. Where `onedrive-check` is available, `onedrive-check <folder> --all` lists links, repositories, environments and caches without changing anything. Run it without a path to audit the whole OneDrive folder. Findings are candidates to review, not permission to delete.
2. Before deleting the folder or moving it into a synced folder, remove the links. In a Brain-activated project, run `brain refresh --agent-system --project PATH --detach --dry-run`, then the same without `--dry-run`, immediately before deleting: it removes what activation linked and every project-settings link a store's `files.json` lists, such as a root `AGENTS.md`, and names every link that remains in the runtime folders. Remove any remaining link itself, non-recursively, and confirm none remain. Never delete recursively through a link.
3. Afterwards, check the Git status of each repository the links pointed to. If tracked files are missing, stop, remove any remaining links, and report it before restoring.

## Propose, delete, verify

1. List exact candidate paths, classification, retained exceptions, and uncertainty. Include counts and logical sizes for a broad audit when they aid the decision.
2. Obtain any approval required by inherited file-safety rules. Apply approval only to the listed targets; a cleanup request is not permission for an unrestricted ignored-file sweep.
3. Immediately before deletion, resolve each target again and verify it is strictly inside the authorized root. Reject the root itself, links/junctions, linked descendants, tracked files, and changed target scope.
4. Stop active writers or defer cleanup. Use literal paths and one shell end-to-end; do not construct deletion commands from untrusted filenames. Avoid blanket `git clean -fdx` and ad-hoc age-based sweeps.
5. Verify approved targets are absent and retained exceptions remain. Report partial failures and residual contents; do not escalate permissions or reset ownership silently to erase unreadable paths.

Follow [Task scratch layout](layout.md#temporary-files) for board-task closure. At landing or parking, resolve the canonical task scratch and check for the same task ID directly under the reused checkout’s `.tmp/job/` and `previous/` inside it. Reconcile misplaced evidence before cleanup. Report unexpected top-level scratch and identify its producer before changing its configuration or removing existing files. At session entry, review retained leftovers against their release conditions. Tool caches may be recreated normally. Verify their producers still use the configured locations.

Report exact paths removed, retained contents and reasons, verification results, and any unreadable paths. For a broad audit, include useful counts and logical bytes removed. Claim actual disk space recovered only when measured.
