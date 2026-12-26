# Standing lanes

A **standing lane** is a permanent branch in a permanent worktree, named after a territory of the tree and owning a declared set of paths. Lanes exist so two streams of work never touch the same file, which makes their merge order irrelevant. Load this when setting up lanes, naming one, writing its claim, or resolving who may enter it.

A lane is resynced after landing and before resuming (`branching.md` § Resync rule, `landing-merge.md` § After merge — clean up) and never lands by itself. This file is how the set is chosen and operated.

## A lane is a territory, not an activity

Name a lane after a region of the tree, never after a kind of work. `fix`, `feat`, `docs` and `refactor` do not partition files — a bugfix and a feature both edit the same module, so two activity-named lanes collide on their first real change. Subsystems partition; verbs do not.

**The claim test:** a lane's territory must be writable as a one-line path list. If the paths cannot be named, the work is not a territory and the lane will not hold.

Use a distinct namespace so the two branch lifetimes are visible at a glance: `lane/<territory>` for standing lanes, `<type>/<short-description>` for transient branches.

## A sweep is not a lane

A cross-cutting project — standardize every figure, rename a convention everywhere, migrate an API across the codebase — must edit call sites in every territory by definition. It cannot own a partition, and parking it in a lane guarantees the collision the lane exists to prevent.

Sweeps get a transient branch: they have an end, they land, they are deleted. The distinction is whether the work finishes. A territory never does; a project does.

## Deriving the set

Read where commits actually land rather than guessing:

```bash
# two-level view -- shows which subtrees inside a large directory carry the load
git log --name-only --format="" -200 <trunk> | grep . | awk -F/ '{print $1"/"$2}' | sort | uniq -c | sort -rn
# top-level view -- run this too, and reconcile the two before drawing claims
git log --name-only --format="" -200 <trunk> | grep . | awk -F/ '{print $1}'      | sort | uniq -c | sort -rn
```

**Run both.** The two-level form splits a FLAT directory into one row per file, so a directory whose files sit directly inside it is scattered across dozens of tiny rows and reads as negligible. Measured in one repo: `tests/` appeared as ≈8 touches in the two-level view and **250 in the top-level view — the second-largest stream in the repository**. A lane set drawn from the first number alone would have mis-assigned the second-biggest territory in the tree.

Then apply four rules:

- **Two to four lanes.** Each costs a worktree — its own environment, its own seeded fixtures — and a resync at every landing. A fifth lane usually means the territories are too fine.
- **Give repo-meta its own lane** where that traffic is real. Task notes, decision records, changelogs and instruction files cannot conflict with code, so isolating them is free, and in many repos it is the largest single stream.
- **No catch-all carrying the majority.** A lane that absorbs most of the traffic is the trunk with extra steps: it buys no isolation and accumulates the divergence lanes are supposed to avoid.
- **Record each claim in the repository's own instructions**, not in an agent's memory. A partition nobody can read is a partition the next session breaks.

Worked shape for a pipeline-style repo:

| Lane | Claims |
|---|---|
| `lane/devmeta` | `dev/**`, `docs/**`, `AGENTS.md`, `README.md` |
| `lane/pipeline` | `src/**`, `tests/**`, `config/**`, workflow definitions |

## Creating a lane

A lane branches from the **trunk**, not from whatever is checked out:

```bash
python <skill>/scripts/worktree-session.py create --task <territory> --type lane --base <trunk>
```

The lane stays local. `git -C <lane-worktree> push -u origin lane/<territory>` publishes it together with every unpushed trunk commit, so run it only when the owner has authorized that push.

If the launcher rejects `--type lane` (versions before it carried the namespace), create it bare and then **sync** — the sync is not optional, it is what applies `worktree_seed` and `worktree_link`:

```bash
git worktree add -b lane/<territory> <workspace>/.worktrees/<repo>/<territory> <trunk>
python <skill>/scripts/worktree-session.py --cwd <lane-worktree> sync
```

A bare `git worktree add` alone yields an unseeded lane: no fixtures, no shared agent config, and a suite that skips rather than fails — the false green `worktrees.md` describes.

**Verify the partition over the CLAIMS, not over the diffs.** Right after cutting, both lanes equal the trunk, so `comm -12` between their diffs prints nothing no matter how badly the claims overlap; reporting that as a pass proves nothing. The check with teeth is that every tracked file matches exactly one lane:

```bash
git ls-files | awk '
  /^(<lane-A globs>)/ {print "A"; next}
  /^(<lane-B globs>)/ {print "B"; next}
  {print "UNCLAIMED\t"$0}' | sort | uniq -c
```

`UNCLAIMED` must be zero, and the globs must be mutually exclusive by construction. Keep the diff-based check for later, once the lanes have diverged — it is the right ongoing check, just not the setup one.

## Routing a task to a lane

The lane set is **closed**: pick from it, and create a new lane only when the owner asks for one. When a task does not fit cleanly:

| Situation | Action |
|---|---|
| Fits one lane | Work there. |
| Fits no lane | Ask. Do not invent a lane and do not approximate into the nearest one. |
| Spans two lanes | Split at the file boundary; the lane owning the primary artifact leads. |
| Cannot be split — it is a sweep | Transient branch from the trunk. |
| Tiny, complete, verified | The trunk directly, per the ordinary landing choice. |

## Occupancy — one session per lane

Never enter a lane another session is working. Two sessions in one worktree share an index and a `HEAD`, which is the failure the whole model exists to prevent, and with a closed lane set there is no spawning a fresh worktree to escape it.

**Git has no liveness signal.** `git worktree list` reports registration, not ownership, so occupancy needs a convention. Two that work:

- **Dirty means occupied** (free). Treat a lane whose worktree has uncommitted changes as taken. It errs toward asking — a lane abandoned dirty yesterday reads as busy — which is the safe direction.
- **A claim file** (explicit). Each lane worktree carries a gitignored `.lane-claim` written at session start with a timestamp and the task, removed at the end. Unambiguous across tools, and a stale claim is visible by its own timestamp.

When a lane is occupied, report it and let the owner decide: wait, postpone, or — if the work is urgent — take a transient branch from the trunk. That branch is an ordinary short-lived branch: it lands and is **deleted immediately**, never parked beside the lanes.

## Health signals

- **Ahead-count climbing.** A lane is a workspace, not a batch. Landing small increments is what keeps the merge cheap and the partition honest — the longer a lane runs unlanded, the likelier another lane reaches its files first.
- **A lane with no upstream.** Lanes outlive the loss window a transient branch accepts; give each one a remote.
- **Lanes that keep needing conflict resolution against each other.** The claims overlap in practice even if they look disjoint on paper. Redraw the boundary or merge the two lanes into one.
- **A lane that has not been touched in months.** It is not a territory, it was a project. Land it and delete it.
