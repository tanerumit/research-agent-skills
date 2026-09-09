# Configuration — `.git-workflow.yml`

Load when a repo has (or wants) a `.git-workflow.yml`, or when resolving which
behavior toggles are active. This file documents the schema the Pre-flight step
reads; the `SKILL.md` **Configuration** section holds the resolution summary.

## Where it lives

A committed `.git-workflow.yml` at the **repo root** — one per repo, so each
repo sets its own ceremony level. It is repo-level (shared across machines via
git), distinct from per-machine config. Absent file → `full` (every default the
skill describes); no migration needed for existing repos.

## Schema

```yaml
# .git-workflow.yml — controls git-workflow ceremony for THIS repo.
mode: branch          # trunk | branch | slot | lane   (ladder; default branch)
                      # `lite`/`full` are permanent aliases for trunk/branch

# Optional overrides. Any subset; each overrides the mode's value.
# auto_push:   false  # true (default) = per-task backup checkpoint | false = explicit-only
#                     # set false where pushes are visible to others (public repo, co-authors, CI)
# isolation_landing: auto  # auto = sequentially land eligible isolation branches | approval = ask first

# Independent isolation policy (not a mode preset):
# worktree_policy: concurrent  # concurrent = isolate known overlap | always = isolate every modifying task

# Optional reusable-slot control plane (default: advisory / no pool):
# session_slots: [session-1, session-2]
# slot_registry: atomic       # advisory | atomic
# integration_mode: hybrid   # approval | hybrid | self

# Untracked state a new worktree needs (all default []):
# worktree_seed:      [fixtures/large]   # COPIED  — written by the task
# worktree_link:      [.claude]          # LINKED  — read, one shared definition
# worktree_provision: ["pixi install"]   # BUILT   — cannot be copied or shared
```

Only `mode` is required when the file exists. Omit any override to inherit the
mode's value. Unknown top-level keys fail validation so misspelled behavior or
release controls cannot silently change intent — this includes the retired
`manual` mode and the retired `branches`, `auto_commit`, and `changelog` keys
(v0.32.0): a config still carrying them fails loudly rather than being
silently reinterpreted.

## Optional versioning policy

`versioning:` opts the repository into release classification and declared
artifact adapters. Its mapping is closed; unknown keys at every nested level
fail validation. Full contract and examples:
`references/versioning.md`.

```yaml
versioning:
  cadence: manual
  adapters:
    - id: git-workflow
      type: brain-skill
      scheme: semver
      root: skills/git-workflow
      carrier: SKILL.md#frontmatter.version
      history: HISTORY.md
      apply: skill-design:brain-skill
      validate: skill-maintenance:brain-skill
      release: null
```

Absence preserves the resolved behavior-mode values and runs no version checks
or carrier writes.

## The ladder → toggle resolution

`mode` is a ladder of complete postures, not a partial preset. Each rung pins
every behavior toggle, and the rungs are ordered by *where work happens* — each
isolates more strongly than the one above it — so choosing a rung replaces
reasoning about the individual keys.

| Toggle | `trunk` | `branch` (default) | `slot` | `lane` |
|---|---|---|---|---|
| where work happens | primary checkout | a branch when risky / multi-session | a claimed persistent worktree | a fresh session per task |
| `auto_push` | `true` | `true` | `true` | `true` |
| `isolation_landing` | `auto` | `approval` ‡ | `auto` | `auto` |
| `worktree_policy` | `concurrent` | `concurrent` | `always` | `always` |
| `slot_registry` | `advisory` | `advisory` | `advisory` | `atomic` |
| `integration_mode` | `approval` † | `approval` † | `approval` † | `self` |
| `session_slots` | `[]` | `[]` | `[session-1]` | `[session-1]` |
| `worktree_seed` | `[]` | `[]` | `[]` | `[]` |
| `worktree_link` | `[]` | `[]` | `[]` | `[]` |
| `worktree_provision` | `[]` | `[]` | `[]` | `[]` |

† Dormant: only `task-done` reads `integration_mode`, and it exists only under
`slot_registry: atomic`. The value is pinned rather than left to a literal so
the two resolvers cannot disagree, and it is pinned to `approval` — the option
that never acts without a human — so that overriding `slot_registry: atomic`
onto one of the upper rungs wakes up conservatively.

‡ Landing gating is a separate axis and does not follow the ladder's order.
`branch` holds its merges because its branches are deliberate feature work;
every other rung's branches exist only to carry concurrent work, so they
self-land once rebased, rechecked, and clean.

`slot` and `lane` both supply one `session_slots` entry. For `lane` it is
required, since `atomic` fails validation with no slot; for `slot` it is the
documented default capacity. Naming `session_slots:` explicitly overrides it,
which is how a repo adds capacity after observing real overlap.

**Choosing between `slot` and `lane`.** Both isolate every modifying task and
use the same `task-*` lifecycle; they differ in the guarantees behind it.
`slot` allocates a persistent, pre-provisioned worktree through the advisory
backend: the environment survives between tasks, so setup is paid once and a
run of small tasks does not each pay for a worktree build, and several tasks may
share one claimed slot before it is parked. It buys none of the mechanical
protections — a dirty slot worktree means occupied, and that is the whole of the
protocol. `lane` adds the fresh session, the write lease scoped before the first
edit, the frozen `ready_sha`, and the exclusive integration claim. Prefer `slot`
when tasks are small and frequent and that ceremony costs more than the drift it
prevents; prefer `lane` when a wrong-session write or a branch that moved after
freezing would actually hurt.

**`lite` and `full` are permanent aliases** for `trunk` and `branch`. They
resolve to exactly their historical values, so no existing config changes
behavior, and the resolved `mode` keeps the *declared* name. Prefer the rung
names in new configs.

Resolution order: **explicit override > rung > `branch` default.** An explicit
key always wins, which is how the rare middle grounds stay reachable: `lane`
plus `integration_mode: hybrid` restores independent `git-integrator`
admission, and `trunk` plus `worktree_policy: always` isolates every modifying
task without adopting claims. Branching behavior is part of the rung itself
rather than a standalone key (isolation worktrees excepted — isolation is
transport, not ceremony, so even `trunk` allows them).

**Adding a rung is four edits, not one.** `PRESETS` is the behavioral source,
but three prose surfaces list the rung names and a reader consults whichever one
is nearest: the **schema comment** above (copied verbatim into every repo's
`.git-workflow.yml`, so it is the surface an owner actually reads when changing
the setting), the **ladder table** in this file, and the **Configuration** table
in `SKILL.md`. Add the rung to all four in the same commit.

A rung missing from the schema comment is invisible at the moment of choosing —
`slot` shipped in v0.49.0 and stayed absent from that comment, so a repo reading
its own config saw a three-rung ladder and could not pick the rung built for it.
Nothing failed; the option simply did not exist for the reader.
`tests/test_versioning_policy.py::test_documented_rungs_match_presets` asserts
all three prose surfaces — the schema comment, the ladder table, and `SKILL.md`'s
Configuration table — against `PRESETS.keys()`, so the rule has a check behind it
rather than resting on this paragraph.

**One preset table, two resolvers.** `versioning_policy.PRESETS` is the single
source; `worktree-session.py` imports it rather than carrying its own defaults.
That import is load-bearing, not tidiness: the launcher and both guard hooks
resolve toggles through it, so a private copy would let `check-config` report a
posture the guard that actually blocks the edit never enforces. Both trees test
the agreement — see `SKILL.md` § *Testing this skill*.

**Turning a posture off is two edits, not one.** This file controls the
mechanics; the repository's own instruction file — `AGENTS.md`, `CLAUDE.md`, or
the equivalent — controls what agents are *told to do*. After changing
`worktree_policy`, `slot_registry`, or `integration_mode`, grep those
instructions for the task verbs (`task-start`, `task-scope`, `task-done`,
`task-land`) and the role names the old posture used. A bullet written without
a config precondition keeps mandating the retired behavior no matter what this
file says, and the flip then reads as "the toggle did nothing" (observed
2026-08-20: two flipped toggles changed no behavior because one unconditional
instruction bullet still routed every lane to a reviewer). The reverse also
holds — turning a posture *on* through config alone leaves agents unaware of the
verbs they are now expected to call.

## What each toggle gates (the bending rules in `SKILL.md`)

- **`auto_push: true`** (default) — off-machine backup without a per-push
  prompt, but **not** a push per commit. Evaluated **once per task, at
  completion**; fires only on the age ≥ 24h (primary) or count ≥ 25 (backstop)
  trigger. Trunk only; integration owner only; attended sessions only; solo,
  unshared trunks only — where a push is visible to other people it is a
  publishing act, so set `auto_push: false` and suggest instead. Triggers and
  limits: **Landing: merge and push** in `SKILL.md`; procedure, the
  shared-trunk heuristic, and the tuning dial: `landing-push.md`.
- **`auto_push: false`** — never push automatically; push only on explicit
  request or `wrap this up`. Surface a suggestion when unpushed work has grown
  enough that losing it would hurt.
- **`isolation_landing: auto`** — a local, unpushed, single-owner branch
  created solely for concurrent-worktree isolation lands after a clean rebase
  and passing documented check. The agent merges it from the main worktree and
  removes the clean branch/worktree. Any conflict, failed check, staged changes
  in the primary checkout, task overlap, or explicit hold leaves the branch for
  user approval. Unrelated *unstaged* modifications in the primary checkout do
  **not** block the landing — the merge command is the gate — and the merge
  report names the dirty paths it landed over; see **Land sequentially** in
  `worktrees.md`.
- **`isolation_landing: approval`** — leave every isolation branch ready and
  wait for an explicit merge decision.
- **`worktree_policy: concurrent`** (default) — create task worktrees when
  another writer is known or plausibly active; preserves direct-to-trunk work
  for an otherwise solitary session.
- **`worktree_policy: always`** — reserve the primary checkout for integration.
  Every modifying task starts in its own task branch and linked worktree before
  the first edit. Read-only sessions may remain in the primary checkout.
  Independent of `isolation_landing` because creation and landing are separate
  decisions. Use the launcher/guard in `worktree-enforcement.md` when this must
  be mechanically reliable rather than agent-honored.
- **`session_slots`** (default `[]`) — neutral persistent worktree names used as
  allocation capacity. Configure at least one with `slot_registry: atomic`.
- **`slot_registry: advisory`** (default) — run the shared `task-*` lifecycle
  cooperatively: allocate configured sessions, infer occupancy from worktree
  state, and derive readiness without filesystem claims or frozen branches.
  Occupancy is the checked-out branch itself, so it survives the session that
  created it, needs no token to re-enter, and ends only at `task-land`. Under
  `worktree_policy: always` the topology guard pins that branch in place; see
  `worktree-enforcement.md`.
- **`slot_registry: atomic`** — keep the same `task-*` entry points, store
  non-expiring claims under the common Git directory, and enforce legal scope,
  readiness, integration, and cleanup transitions. The older `slot-*` surface
  remains compatibility/admin syntax. Full contract: `session-slots.md`.
- **`integration_mode: approval`** (default) — every READY task waits for owner
  approval before `git-integrator` starts.
- **`integration_mode: hybrid`** — a READY task with no release, scientific,
  numerical, public-API, migration, destructive, dependency, or configuration
  risk flag reports automatic-dispatch eligibility; flagged work waits for
  approval. The runtime adapter performs dispatch. Hybrid changes approval
  routing only; an atomic READY lane still goes through `git-integrator`.
- **`integration_mode: self`** — the atomic lane machinery runs in full, but no
  separate reviewer is dispatched: an unflagged READY lane reports
  `SELF_INTEGRATE` and the session that froze it runs the integration-owner
  commands from the primary checkout. This is the switch for keeping lane
  protection without a second agent. It trades away independent admission — an
  unrelated reader of the full merge-base diff — and nothing else: the frozen
  `ready_sha`, exclusive integration lock, post-merge assertions, ancestry proof
  before cleanup, and revoked write lease all still apply, and a flagged lane
  still waits for the owner. Prefer `approval` or `hybrid` wherever a second
  reader is worth its cost; reach for `self` in a solo repo where the reviewer
  round-trip buys less than it costs.
- **`worktree_seed`** (default `[]`) — repo-relative paths **copied** into every
  new worktree. `git worktree add` brings tracked files only, so untracked-but-
  required trees (test fixtures, sample corpora, vendored data kept out of
  history) are missing in a fresh worktree. Where the suite *skips* on their
  absence rather than failing, the worktree reports a **green suite that never
  ran the affected layer** — a false gate, and worse than a red one. List the
  specific subtrees, not their parent, and see `worktrees.md` for why they
  must be copied rather than linked.

  ```yaml
  worktree_seed:
    - test_case/test_local
    - test_case/basin_map_fixture
  ```

  An inline flow list (`worktree_seed: [a, b]`) is equivalent. Entries must be
  repo-relative and may not contain `..`; a missing source is reported and
  skipped, not fatal.

- **`worktree_link`** (default `[]`) — repo-relative paths **symlinked** into
  every new worktree; the counterpart to `worktree_seed` for untracked state a
  tool *reads* instead of writes. Per-user agent and editor configuration
  (`.claude/`, `.codex/`, `.agents/`, `.vscode/`) is the case: gitignored, so
  `git worktree add` leaves it behind, and its absence **downgrades the session
  silently** — project skills and personas simply drop out of the catalog with
  no error, and under `worktree_policy: always` that is every modifying task.
  Copy is the wrong verb here: a configuration directory's value is that there
  is one of it, and a copy answers with last week's version. It is also lossy —
  a primary whose entries are themselves symlinks into an artifact repository
  gets dereferenced by a copy.

  ```yaml
  worktree_link:
    - .claude
    - .codex
    - .agents
  ```

  Same parsing and validation as `worktree_seed` (inline flow list accepted;
  repo-relative, no `..`; missing source reported, not fatal). On Windows the
  launcher falls back to a directory junction where symlink creation is not
  permitted. Reapply either list to a worktree that already exists with
  `worktree-session.py sync` (`worktree-enforcement.md`).

  **Ignore these paths without a trailing slash.** The pattern that hides the
  primary's `.claude/` **directory** stops matching once the worktree's entry is
  a symlink, because Git reads a symlink as a file — so linking makes the path
  appear as untracked in every `git status`, one `git add -A` from committing an
  absolute path that means nothing on another machine. Write `.claude`, not
  `.claude/`. The launcher runs `git check-ignore` after each link and says so
  when this fires, rather than leaving it to be noticed.

- **`worktree_provision`** (default `[]`) — shell commands **run inside** each
  new worktree, after seeding and linking, by `create` / `start` / `session-create`.
  The third case after copy and link: state that can only be **built**.

  ```yaml
  worktree_provision:
    - pixi install
    - pixi run install
  ```

  A conda or pixi prefix, a virtualenv, and `node_modules` all embed absolute
  paths, so *copying* one into a second worktree yields a subtly broken
  environment, and *linking* one points two checkouts at a single mutable
  prefix — the shared state worktrees exist to prevent. Building is the only
  correct option, and it is the one the other two keys cannot express.

  Entries are commands, not paths, so the repo-relative/no-`..` rules do **not**
  apply. They run through the platform shell with the worktree as the working
  directory, in the order given.

  **A failing command is reported, not fatal.** Provisioning is usually a long
  network build; the checkout, its seeds, and its links are all still correct
  when it fails, so the launcher prints the non-zero exit, names the command to
  rerun, and continues to the next one. Skip the whole step for one invocation
  with `--no-provision`.

  **Nothing else in the lifecycle notices a missing environment.** It is
  gitignored, so `git status` is silent, the worktree looks healthy, and the gap
  surfaces only when a run reaches the layer that is absent. `sync` does not run
  provisioning — it restores missing seeds and links, and re-running an
  environment build is neither cheap nor always idempotent. Where a repo can
  verify its own environment, run that check after creating a worktree rather
  than trusting the create succeeded.

## Examples

Most repos need one line. A repo that wants no branch ceremony, commits
finished work to the trunk, and gets the per-task backup checkpoint:

```yaml
mode: trunk
```

A repo whose tasks are small and frequent: every task isolated in persistent,
pre-provisioned capacity through the advisory `task-*` lifecycle, with no
filesystem claim or frozen-readiness state machine:

```yaml
mode: slot
```

Filesystem-backed atomic task lanes, each task in a fresh session against a
frozen readiness SHA, integrating itself:

```yaml
mode: lane
```

A shared or public repo — pushes are visible to others, so backup must stay a
deliberate act:

```yaml
mode: branch
auto_push: false
```

The overrides below exist for the middle grounds a rung does not cover. A repo
that wants isolation worktrees but always wants to decide their merge:

```yaml
mode: trunk
isolation_landing: approval
```

Lanes, but with independent `git-integrator` admission restored and capacity
raised after observed overlap:

```yaml
mode: lane
session_slots: [session-1, session-2]
integration_mode: hybrid
```

Every modifying session starts isolated, but without adopting claims, scope
leases, or frozen readiness:

```yaml
mode: branch
worktree_policy: always
```

## Enforcement boundary

These toggles are **agent-honored**, not mechanically enforced by Git: the
Pre-flight step reads the file and the gating sections obey it. They express
preference, not a security boundary. For `worktree_policy: always`, use
`references/worktree-enforcement.md`'s launcher as the enforcement floor and
optionally add its native edit-tool guard. For other guaranteed blocks, use a
runtime hook or repository hook appropriate to the protected action.
