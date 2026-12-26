# Layout — command shapes

Whole-command patterns that go beyond one page of regions: status commands, output modes, multi-phase routers, and multi-command dispatchers. Read when the command is not a single linear report. The second half covers patterns that span the whole output: empty states, findings lists, errors, next-hints, `--json`, and anti-patterns.

> **Older examples.** Some examples below predate the Plain preset. Where they differ from `style.md`, the preset wins: the receipt under `Done` carries a bold verdict and its metrics; a status tally reads `N ok · N warn · N fail · Verdict` with no `Done`; an action no-op is one line with no receipt heading; fix and next instructions are blue; quiet mode drops success receipts. Helper output is described as the helpers currently behave.

## Status commands — the `codex doctor` archetype

A read-only health / inventory / diagnostic command (`tool status`, `tool doctor`) is its own archetype, and its canonical shape is the `codex doctor` report grid. This is where the status glyph vocabulary and the report-layout helpers (`report_title`, `check_row`, `detail_row`, `rule`, `status_tally`, `hint_footer`) live. Four rules set it apart from an action command:

- **The grid is check rows over detail rows.** Group the checks under bold Title-Case group headings (`banner("Environment")`); one `check_row(state, name, summary)` per subject at col 2; the expanded key/value evidence in `detail_row(key, value)`s at col 6, shown by default and suppressed in a `--summary`-style compact view (check rows only). For a subject with a handful of numeric kinds a pill summary still works, and a many-subject / many-metric case still earns an aligned table — but the check-row grid is the default status body.
- **State glyphs, not diff glyphs.** Every row keys on `✓ ○ ↑ ⚠ ✗` (`status_glyph()`), never `+ ~ = -`. A status command reports *state*, not *change*.
- **The verdict rides the tally, not a top headline** (`verdict_home`): `status_tally()` closes the run with `17 ok · 1 idle · 0 warn · 0 fail  ok`, or `… 1 fail  failed` on a problem run. `Needs Attention` still leads a problem run (below), so the fix stays scroll-free. Don't also print a top headline — the tally states the verdict once.
- **`--json` is required.** A status command is the kind of thing aggregators and CI gate on, so it must emit a parseable envelope (see **`--json` mode discipline**).

A clean run, in the `codex doctor` shape (abridged):

```
Brain Doctor v0.5.0 · windows-x86_64

Environment
  ✓ system       en-GB
      os                       Windows 11 [64-bit]
      LANG                     en_GB.UTF-8
  ✓ git          git version 2.54.0
      repo root                ~/workspace/brain
      branch                   master

Configuration
  ✓ config       loaded
  ○ app-server   not running (ephemeral mode)

─────────────────────────────────────────────────────────────
17 ok · 1 idle · 0 warn · 0 fail  ok

--summary compact output       --all expand truncated lists
--json redacted report
```

`report_title()` heads the run; each `banner()` group heads a Title-Case zone with its `check_row()`s; `detail_row()`s carry the evidence; a full-width `rule()` sets off the `status_tally()`; `hint_footer()` advertises the other modes. `--summary` drops the detail rows, `--all` expands truncated lists — the two hints the footer names.

**On a problem run, `Needs Attention` leads** (reader-first ordering) so the fix is scroll-free, then the grid, then the tally carries the `failed` verdict:

```
Needs Attention
  config — could not be loaded
    ✗ ~/.config/tool/config.toml  parse error at line 4
  → fix: tool config edit

Configuration
  ✗ config       could not be loaded
  ✓ auth         auth is configured

─────────────────────────────────────────────────────────────
9 ok · 1 idle · 0 warn · 1 fail  failed
```

`Needs Attention` blocks one dirty subject each (`subject — reason`, offending items glyphed `✗`/`⚠` at col 4, a `→ fix:`). A non-blocking roll-up (drift, stale, pending — the `↑`/notes state) goes in a `Notices` group and **never** counts toward the `fail` tally. The verdict closes the run, stated once.

## Output modes (when the command needs them)

Not every CLI needs more than a default mode — a single-shot one-banner tool can skip this entirely. When a command does support modes, use these names and meanings so the flag matrix reads the same across the project. Add modes incrementally: a batch command needs at least `--verbose` (to swap the bar for per-item detail); add `--quiet` when callers will script around it; add `--json` only when there's a real machine consumer.

Resolve the active mode via `output_mode_from_args(args)`. The four canonical modes give graduated output:

| Mode      | Shows                                          | Suppresses |
| --------- | ---------------------------------------------- | ---------- |
| `default` | earned regions, changes, one verdict | unchanged inventory, debug detail |
| `verbose` | everything `default` shows + per-item body detail | nothing |
| `quiet` | requested data, essential diagnostics | success receipts, headings, progress, hints |
| `json`    | one JSON envelope to stdout                    | all banners |

**`--verbose` is the verbosity axis — don't overload it, and don't alias it.** These four modes vary *how much of one run* is printed; they never change *what the command does*. A flag that switches the command to a deeper or different operation — a shallow summary vs a full per-item recompute, a fast check vs an exhaustive one — is a separate, orthogonal axis. Name that flag for the operation (`--detail`, `--deep`, `--full`, `--strict`), never as a synonym for `--verbose`, and never reach for `--detail`/`--details` when you only mean "print more." The two compose: a command may carry both and combine them (`--detail --verbose` = run the deep operation, then print every line of it). Keep `--verbose` reserved for verbosity so the flag reads the same in every command, and so `output_mode_from_args()` stays authoritative for the print mode.

Implementation skeleton:

```python
mode = output_mode_from_args(args)
show_context = mode not in ("quiet", "json")
show_summary = mode not in ("quiet", "json")

if show_context:
    print(banner("Description"))  # only when needed
    print(f"  {desc_text}")
    print()
    print(banner("Settings"))  # only when needed
    # ...

# body — per-item lines only in verbose
if mode == "verbose":
    for entry in entries:
        print(f"    {marker} {entry.name}  {context}")

if mode == "json":
    print(json.dumps(envelope, indent=2))
    return

if mode == "quiet":
    # Emit requested data if applicable, and essential diagnostics to stderr.
    # Preserve the operation's exit status; do not print a success receipt.
    return

if show_summary:
    print(banner("Summary"))
    # ...

if has_action_needed:
    print(banner("Needs Attention"))
    # ...

print(banner("Done"))
print(f"  {mode_badge(args.dry_run)}  {dim('elapsed:')} {elapsed_str(time.monotonic() - t_start)}")
if mode == "default" and changed:
    print(f"  {dim('→ details:')} {dim(f'rerun with --verbose to list the {changed} changes')}")
```

Suppress `next_hint()` in `quiet` and `json` modes — it corrupts parseable streams and adds noise quiet readers don't want.

Existing commands may document quiet as a compact report. Preserve that contract until explicitly migrating the command; use a separately named summary mode for a compact human report in new interfaces. Quiet never changes what work runs.

## Multi-phase routers — `section_banner` + summary envelope

A router (one command that runs several subcommands in sequence) wraps each phase with `section_banner` so the reader sees the phase change. Each subscript still emits its own `summary` / `needs attention` / `done` inside.

For the **combined summary** at the end, use a temp summary directory:

1. Router creates a temp dir and sets `BRAIN_SUMMARY_DIR` (or your project's convention) before running subscripts.
2. Each subscript, at its `done` line, writes a small JSON envelope (`{phase, mode, elapsed_ms, counts}`) to `<dir>/<phase>.json`.
3. After both subscripts return, router reads the envelopes and emits one final `section_banner("router :: summary")` block with one row per phase plus an aggregate elapsed line. A full-width `rule()` above each `section_banner()` gives the phase break a hard visual edge (`codex doctor` demarcates zones the same way — a heading over a rule, not a boxed banner).

```
─────────────────────────────────────────────────────────────
Router :: Phase-A

Description
  ...

Done
  [apply]  elapsed: 41ms

─────────────────────────────────────────────────────────────
Router :: Phase-B

Description
  ...

Done
  [apply]  elapsed: 175ms

─────────────────────────────────────────────────────────────
Router :: Summary

  phase-a   + 67 created · - 0 skipped · 41ms
  phase-b   ~ 50 re-pointed · = 8 unchanged · 175ms

  [apply]  all phases  elapsed: 216ms
```

Suppress the combined summary in `--quiet` and `--json` (the per-phase JSON envelopes are the machine-readable equivalent).

## Multi-command dispatchers — discovery and error paths

A dispatcher such as `brain <noun> [verb] [flags]` is a navigation surface before it is a command runner. Its default output should answer three questions in order: what can I run, what runs by default, and what should I try next. Keep dispatcher listings compact; delegate detailed flags to the final command's `--help`. That leaf `--help` follows **Help-page layout** (argparse-native `usage:` / `options:` + an `examples:` epilog). The dispatcher landing pages below are hand-rendered — argparse can't produce a noun/verb navigation surface — so, being run-time surfaces, they use the same bold **Title Case** region headings as everything else.

Use the `brain` dispatcher layout as the model for noun/verb CLIs. Replace names and examples for other tools, but keep the region sequence and default markers stable.

Top-level listing:

```
tool
  Project maintenance CLI.

Usage
  tool <noun> [verb] [flags]

Groups
  config        inspect and update configuration           default: status
  data          manage imported datasets                   default: status
  docs          maintain generated documentation           default: check
  notes         lint captured notes                        default: check

Top-Level
  status        aggregate health across the project

Aliases
  cfg           config

Try
  tool docs --help
  tool config sync --dry-run
```

Group help:

```
docs
  maintain generated documentation.

Usage
  tool docs <verb> [flags]

Verbs
  check   read-only documentation health                                   default
  fix     apply safe documentation fixes
  build   rebuild generated documentation

Examples
  tool docs check
  tool docs check --help
  tool docs fix --help
```

Rules:

- Include `usage` on both top-level and group help. A group help page is a command landing page, not just a verb table.
- Use the top title (`brain`, `wiki`, etc.) as the product or noun name, followed by one short sentence. Do not add a separate `description` region to dispatcher landing pages unless the page is doing real work.
- Mark defaults in text (`default` or `default: <verb>`), not with a pointer glyph that can imply selection or expansion.
- Show aliases only where they help discovery: a short `aliases` region is enough; do not duplicate aliased groups in the main table.
- Keep `try` / `examples` to two or three copy-paste commands. Prefer the next likely workflow step over exhaustive coverage.
- Align columns with `pad()` when names or descriptions are colourized.

Unknown noun or verb errors are part of discovery. Print the error and smallest useful recovery listing together on stderr, then return a nonzero exit status. Explicitly requested help goes to stdout and succeeds.

```
✗ unknown verb
  reason  `nope` is not a verb under `docs`
  → try:  tool docs --help
```

Then print a short nearby list:

```
Available Verbs
  check   read-only documentation health                                   default
  fix     apply safe documentation fixes
  build   rebuild generated documentation

Examples
  tool docs check
  tool docs check --help
  tool docs fix --help
```

A clean default run should be summary-first; a problem run still leads with `needs attention` (see **Reader-first ordering**). Either way, if a default command can emit a long item list, cap the default view and point at `--verbose` or `--json`.

```
Raw
  113 total · 76 untriaged · 0 triaged · 37 cleaned

Summary
  inbox:      76 untriaged · 37 cleaned
  attention:  76 item(s) need promotion or cleanup

Untriaged
  inputs/.template-clone/.dockerignore
  inputs/.template-clone/.gitattributes
  inputs/.template-clone/.gitignore
  ... 73 more

Done
  [report]  elapsed: 389ms
  -> details: tool data status --verbose
```

Use full listings in `--verbose` and structured complete listings in `--json`. Quiet suppresses report decoration and success chatter while preserving requested data and essential diagnostics. Apply the compatibility rule above when an existing status command defines quiet as a compact report.

## Layout — cross-cutting patterns

Patterns that span the whole output rather than sitting in one region: empty states, findings lists, actionable errors, next-hints, and `--json` discipline. Read at review time, or when a command's edges feel unfinished.

### Beyond regions — patterns that span the output

#### Empty-state messages

When a walk/scan finds nothing, don't print an empty body region with `total: 0 · skipped: 0`. Replace with a friendly affirmation that says *why* there's nothing to do:

```
Scan
  = target/ has nothing to process — already in the desired state

Done
  [apply]  ✓ nothing to do
```

The `=` (dim) glyph signals "already in target state"; the prose line answers "did it work?" without making the reader count zeros. For a command with nothing else to report, collapse the whole thing to a single Tier-0 line: `= target/ already clean — nothing to do`.

#### Findings lists — lead with the takeaway, let the glyph carry status

When a region lists many similar findings (broken links, lint errors, drifted files), a raw dump makes the reader reconstruct the verdict. Three rules keep it scannable:

1. **Lead with a one-line headline** that answers the question before the list: `6 broken · 0 auto-fixable — each needs a manual fix`. The reader should learn the verdict without counting rows.
2. **Let the glyph carry the status; never repeat it per line.** If every row reads `✗ … no candidate (dangling)`, the red `✗` already means "broken" — drop the trailing text. Reserve per-line text for the *actionable extra*: a fixable row's proposed target, an ambiguous row's candidates.
3. **Drop classification jargon.** Internal tags (`10-sources/md-link`, `tier/kind`) mean nothing to the reader — cut them, or move them behind `--verbose`.

Make the `done` line and its hint **match the outcome**, never generic: `→ next: <cmd> --apply` when there's something to apply, `→ fix: edit or remove the N items above` when the reader must act by hand. Avoid a post-success hint like "verify nothing regressed" after a dry-run that changed nothing.

```
  BEFORE (cluttered)                        AFTER (headline + glyph)
links                                     links
  docs/index.md                             6 broken · 0 auto-fixable — each needs a manual fix
    ✗ sources/md-link ../a.md  no candidate
    ✗ sources/md-link ../b.md  no candidate   docs/index.md
done                                            ✗ ../a.md
links: 0 fixable, 0 ambiguous, 6 dangling       ✗ ../b.md
→ next: brain status — verify nothing …   done
                                            [dry-run]  6 broken links, none auto-fixable · nothing written
                                            → fix: edit or remove the 6 items above
```

#### Actionable errors — `cli_error(action, reason, hint)`

Replace bare `stderr.write("foo: bar\n")` with the canonical structured block. Always include a `hint:` when there's a sensible next command to paste; omit only when there genuinely isn't one.

```
✗ build failed
  reason  config.yml has no `targets:` block
  → try:  add at least one target under targets:, or pass --config=other.yml
```

`✗` is red, `→ try:` is cyan, body text is plain. This format makes errors scannable in long terminal scrollback and tells the reader *how to fix it*, not just *what went wrong*.

#### Next-hint after success — `next_hint(text)`

Add `→ next: <command>` only when a useful next step follows from the result. Routine success needs no hint. Keep the hint with a requested human report; when stdout carries data, send the hint to stderr or omit it. `next_hint()` prints to stdout, so use it only in the human-report case.

```
→ next: mytool verify --strict
```

**Always suppress** when the run is producing machine-consumable output (`--json`, `--quiet`, redirected stdout in some pipelines). The hint would corrupt parseable streams.

#### `--json` mode discipline

Any read-heavy, status-style, or sync command should accept `--json` and emit a parseable envelope when set, with all banners suppressed. Envelope shape:

```json
{
  "phase": "external",
  "mode": "dry-run",
  "elapsed_ms": 175,
  "counts": {
    "created": 67,
    "skipped": 0,
    "failed": 0,
    "unchanged": 0
  },
  "action_needed": {
    "orphans": [...],
    "broken": [...],
    "conflicts": []
  }
}
```

Required keys:

- `phase` — what ran (subcommand or scope name).
- `mode` — `"apply"` or `"dry-run"`. Mirrors the `mode_badge()`.
- `elapsed_ms` — integer milliseconds (`int(seconds * 1000)`).
- `counts` — per-kind tallies. Keys depend on the command but should match the `summary` rows.
- `action_needed` — present when the `needs attention` region ran; arrays of named items the user should act on.

Multi-phase routers can emit one envelope per phase (back-to-back JSON documents — consumers split on `}\n{`) or wrap them in a single outer envelope when output capture is feasible.

This makes the CLI composable with shell pipelines, CI gates, and aggregator commands. The console output stays human-first; JSON is the explicit opt-in for machines.

### Anti-patterns — do NOT

A scannable do-NOT list. Check a run against it before shipping.

- Decorative banners on a trivial (tier-0) command — emit one line and stop.
- Colour with no glyph or text cue — invisible under `NO_COLOR` and to screen readers.
- Reusing a glyph for a second meaning.
- Glyphing a broken / missing / conflicting state `~` (cyan) — `~` is benign drift; breakage is `x` (or `!` for a softer warning).
- Leading with summary counts when a failure is unresolved — lead with `needs attention` (see **Reader-first ordering**).
- Stating the verdict twice — once as a top headline and again in the done line. Pick one home per archetype (`verdict_home`).
- Printing a zeros line (`total: 0 · skipped: 0`) instead of an empty-state affirmation.
- Mixing a table and pill summaries in one region (unless one row is the total).
- Elapsed time as the most prominent content.
- Any hint or colour in `--json` output.
