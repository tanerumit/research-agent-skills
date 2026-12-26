# Configuration — `.git-workflow.yml`

Load when a repo has (or wants) a `.git-workflow.yml`, or when resolving which behavior toggles are active. This file documents the schema the Pre-flight step reads; the `SKILL.md` **Mode resolution** section holds the resolution summary.

## Where it lives

A committed `.git-workflow.yml` at the **repo root** — one per repo, so each repo sets its own ceremony level. It is repo-level (shared across machines via git), distinct from per-machine config. Absent file → `branch` mode with explicit-only pushing. Existing explicit overrides remain authoritative.

## Schema

```yaml
# .git-workflow.yml — controls git-workflow ceremony for THIS repo.
mode: branch          # trunk | branch | slot | lane   (ladder; default branch)
                      # `lite`/`full` are permanent aliases for trunk/branch

# Optional overrides. Any subset; each overrides the mode's value.
# auto_push:   true   # opt-in attended trunk backup | false (default) = explicit-only
# isolation_landing: auto  # auto = sequentially land eligible isolation branches | approval = ask first

# Independent isolation policy (not a mode preset):
# worktree_policy: none       # none = primary checkout only | concurrent = isolate known overlap | always = isolate every modifying task
# primary_maintenance_paths: [dev/]  # optional primary-checkout maintenance subtrees; default []

# Optional reusable-slot control plane (default: advisory / no pool):
# session_slots: [session-1, session-2]
# slot_registry: atomic       # advisory | atomic
# integration_mode: hybrid   # approval | hybrid | self

# Untracked state a new worktree needs (all default []):
# worktree_seed:      [fixtures/large]   # COPIED  — written by the task
# worktree_link:      [.claude]          # LINKED  — read, one shared definition
# worktree_provision: ["pixi install"]   # BUILT   — cannot be copied or shared

# Opt-in Git hook guard (default off); see "Attribution guard" below:
# attribution_guard: strict   # off | attribution | strict
```

Only `mode` is required when the file exists. Omit any override to inherit the mode's value. Unknown top-level keys fail validation so misspelled behavior or release controls cannot silently change intent — this includes the retired `manual` mode and the retired `branches`, `auto_commit`, and `changelog` keys (v0.32.0): a config still carrying them fails loudly rather than being silently reinterpreted.

## Optional versioning policy

`versioning:` opts the repository into release classification and declared artifact adapters. Its mapping is closed; unknown keys at every nested level fail validation. Full contract and examples: `references/versioning.md`.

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

Absence preserves the resolved behavior-mode values and runs no version checks or carrier writes.

## The ladder → toggle resolution

`mode` is a ladder of complete postures, not a partial preset. Each rung pins every behavior toggle, and the rungs are ordered by *where work happens* — each isolates more strongly than the one above it — so choosing a rung replaces reasoning about the individual keys.

| Toggle | `trunk` | `branch` (default) | `slot` | `lane` |
|---|---|---|---|---|
| where work happens | primary checkout | a branch when risky / multi-session | a claimed persistent worktree | a fresh session per task |
| `auto_push` | `false` | `false` | `false` | `false` |
| `isolation_landing` | `auto` | `approval` ‡ | `auto` | `auto` |
| `worktree_policy` | `concurrent` | `concurrent` | `always` | `always` |
| `slot_registry` | `advisory` | `advisory` | `advisory` | `atomic` |
| `integration_mode` | `approval` † | `approval` † | `approval` † | `self` |
| `session_slots` | `[]` | `[]` | `[session-1]` | `[session-1]` |
| `worktree_seed` | `[]` | `[]` | `[]` | `[]` |
| `worktree_link` | `[]` | `[]` | `[]` | `[]` |
| `worktree_provision` | `[]` | `[]` | `[]` | `[]` |

† Dormant: only `task-done` reads `integration_mode`, and it exists only under `slot_registry: atomic`. The value is pinned rather than left to a literal so the two resolvers cannot disagree, and it is pinned to `approval` — the option that never acts without a human — so that overriding `slot_registry: atomic` onto one of the upper rungs wakes up conservatively.

‡ Landing gating is a separate axis and does not follow the ladder's order. `branch` holds its merges because its branches are deliberate feature work; every other rung's branches exist only to carry concurrent work, so they self-land once rebased, rechecked, and clean.

`slot` and `lane` both supply one `session_slots` entry. For `lane` it is required, since `atomic` fails validation with no slot; for `slot` it is the documented default capacity. Naming `session_slots:` explicitly overrides it, which is how a repo adds capacity after observing real overlap.

**Choosing between `slot` and `lane`.** Both isolate every modifying task and use the same `task-*` lifecycle; they differ in the guarantees behind it. `slot` allocates a persistent, pre-provisioned worktree through the advisory backend: the environment survives between tasks, so setup is paid once and a run of small tasks does not each pay for a worktree build, and several tasks may share one claimed slot before it is parked. It buys none of the mechanical protections — a dirty slot worktree means occupied, and that is the whole of the protocol. `lane` adds the fresh session, the write lease scoped before the first edit, the frozen `ready_sha`, and the exclusive integration claim. Prefer `slot` when tasks are small and frequent and that ceremony costs more than the drift it prevents; prefer `lane` when a wrong-session write or a branch that moved after freezing would actually hurt.

**`lite` and `full` are permanent aliases** for `trunk` and `branch`. They resolve to the same canonical preset as their named rung. The new default `auto_push: false` also applies to aliases; an explicit `auto_push: true` continues to opt in. Prefer the rung names in new configs.

Resolution order: **explicit override > rung > `branch` default.** An explicit key always wins, which is how the rare middle grounds stay reachable: `lane` plus `integration_mode: hybrid` restores independent admission, and `trunk` plus `worktree_policy: always` isolates every modifying task without adopting claims. Branching behavior is part of the rung itself rather than a standalone key (isolation worktrees excepted — isolation is transport, not ceremony, so even `trunk` allows them).

**Adding a rung is four edits, not one.** `PRESETS` is the behavioral source, but three prose surfaces list the rung names and a reader consults whichever one is nearest: the **schema comment** above (copied verbatim into every repo's `.git-workflow.yml`, so it is the surface an owner actually reads when changing the setting), the **ladder table** in this file, and the **Mode resolution** table in `SKILL.md`. Add the rung to all four in the same commit.

A rung missing from the schema comment is invisible at the moment of choosing — `slot` shipped in v0.49.0 and stayed absent from that comment, so a repo reading its own config saw a three-rung ladder and could not pick the rung built for it. Nothing failed; the option simply did not exist for the reader. `tests/test_versioning_policy.py::test_documented_rungs_match_presets` asserts all three prose surfaces — the schema comment, the ladder table, and `SKILL.md`'s Configuration table — against `PRESETS.keys()`, so the rule has a check behind it rather than resting on this paragraph.

**One preset table, two resolvers.** `versioning_policy.PRESETS` is the single source; `worktree-session.py` imports it rather than carrying its own defaults. That import is load-bearing, not tidiness: the launcher and both guard hooks resolve toggles through it, so a private copy would let `check-config` report a posture the guard that actually blocks the edit never enforces. Both trees test the agreement — see `testing.md`.

`worktree_policy: none` disables linked worktrees for a repository. Risky or multi-session work still uses a branch in the primary checkout; the branch's landing rule remains controlled independently by `isolation_landing`.

**Turning a posture off is two edits, not one.** This file controls the mechanics; the repository's canonical `AGENTS.md` controls what agents are *told to do*. After changing `worktree_policy`, `slot_registry`, or `integration_mode`, grep those instructions for the task verbs (`task-start`, `task-scope`, `task-done`, `task-land`) and the role names the old posture used. A bullet written without a config precondition keeps mandating the retired behavior no matter what this file says, and the flip then reads as "the toggle did nothing" (observed 2026-08-20: two flipped toggles changed no behavior because one unconditional instruction bullet still routed every lane to a reviewer). The reverse also holds — turning a posture *on* through config alone leaves agents unaware of the verbs they are now expected to call.

## Explicit options

Before interpreting or changing overrides or seed/link/provision keys, load `configuration-options.md` for their authority and lifecycle contracts.

## Examples

Most repos need one line. A repo that wants no branch ceremony and commits finished work to the trunk without automatic pushing:

```yaml
mode: trunk
```

A repo whose tasks are small and frequent: every task isolated in persistent, pre-provisioned capacity through the advisory `task-*` lifecycle, with no filesystem claim or frozen-readiness state machine:

```yaml
mode: slot
```

Filesystem-backed atomic task lanes, each task in a fresh session against a frozen readiness SHA, integrating itself:

```yaml
mode: lane
```

A repo whose owner authorizes attended backup pushes to a private solo trunk:

```yaml
mode: branch
auto_push: true
```

This opt-in does not authorize publication, deployment, or an unattended push.

The overrides below exist for the middle grounds a rung does not cover. A repo that wants isolation worktrees but always wants to decide their merge:

```yaml
mode: trunk
isolation_landing: approval
```

Lanes, but with independent admission (`session-slots.md`) restored and capacity raised after observed overlap:

```yaml
mode: lane
session_slots: [session-1, session-2]
integration_mode: hybrid
```

Every modifying session starts isolated, but without adopting claims, scope leases, or frozen readiness:

```yaml
mode: branch
worktree_policy: always
```

## Attribution guard

`attribution_guard` is the one key Git enforces itself. Set it for a repository whose history must carry no Claude/Codex attribution, typically one published under another organization; leave it unset for private projects.

- `attribution` blocks assistant co-author and session trailers, session or product links, "Generated with" and robot footers, and assistant author/committer/tagger identities.
- `strict` also blocks any message mention of Claude, Anthropic, Codex, OpenAI, ChatGPT or GPT-n, including paths such as `CLAUDE.md` or `.codex/`.
- Copilot is never blocked. A human author named Claude passes; the word does not, under `strict`.

The setting takes effect only after installation into the clone's effective hooks directory (`core.hooksPath`, else `.git/hooks`), once per clone and after every change to the value or the hooks:

```text
python ~/.agents/skills/git-workflow/scripts/attribution_guard.py install
python ~/.agents/skills/git-workflow/scripts/attribution_guard.py check
```

Run `install` with the interpreter the hooks should use; it records that interpreter and the script path. It adds managed `commit-msg` and `pre-push` blocks; the pre-push scan covers rebased, cherry-picked or `commit-tree` commits that never ran `commit-msg`. Setting `off` and reinstalling removes the blocks. Server-side merges and pull-request text never pass through local hooks.

## Enforcement boundary

These toggles are **agent-honored**, not mechanically enforced by Git: the Pre-flight step reads the file and the gating sections obey it. They express preference, not a security boundary. For `worktree_policy: always`, use `references/worktree-enforcement.md`'s launcher as the enforcement floor and optionally add its native edit-tool guard. For other guaranteed blocks, use a runtime hook or repository hook appropriate to the protected action. `attribution_guard` is the exception: its installed Git hooks enforce it, and the user-global `block-commit-no-verify` agent hook refuses `--no-verify` and `-c core.hooksPath` bypasses of any repository's hooks.
