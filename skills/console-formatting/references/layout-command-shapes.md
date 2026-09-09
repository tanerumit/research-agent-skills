# Layout — command shapes

Whole-command patterns that go beyond one page of regions: status commands, output modes, multi-phase routers, and multi-command dispatchers. Read when the command is not a single linear report.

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

---

## Output modes (when the command needs them)


Not every CLI needs more than a default mode — a single-shot one-banner tool can skip this entirely. When a command does support modes, use these names and meanings so the flag matrix reads the same across the project. Add modes incrementally: a batch command needs at least `--verbose` (to swap the bar for per-item detail); add `--quiet` when callers will script around it; add `--json` only when there's a real machine consumer.

Resolve the active mode via `output_mode_from_args(args)`. The four canonical modes give graduated output:

| Mode      | Shows                                          | Suppresses |
| --------- | ---------------------------------------------- | ---------- |
| `default` | description, steps, settings, summary, needs attention, done | per-item body detail |
| `verbose` | everything `default` shows + per-item body detail | nothing |
| `quiet`   | needs attention, done                          | description, steps, settings, summary |
| `json`    | one JSON envelope to stdout                    | all banners |

**`--verbose` is the verbosity axis — don't overload it, and don't alias it.** These four modes vary *how much of one run* is printed; they never change *what the command does*. A flag that switches the command to a deeper or different operation — a shallow summary vs a full per-item recompute, a fast check vs an exhaustive one — is a separate, orthogonal axis. Name that flag for the operation (`--detail`, `--deep`, `--full`, `--strict`), never as a synonym for `--verbose`, and never reach for `--detail`/`--details` when you only mean "print more." The two compose: a command may carry both and combine them (`--detail --verbose` = run the deep operation, then print every line of it). Keep `--verbose` reserved for verbosity so the flag reads the same in every command, and so `output_mode_from_args()` stays authoritative for the print mode.

Implementation skeleton:

```python
mode = output_mode_from_args(args)
show_context = mode not in ("quiet", "json")
show_summary = mode not in ("quiet", "json")

if show_context:
    print(banner("description"))
    print(f"  {desc_text}")
    print()
    print(banner("settings"))
    # ...

# body — per-item lines only in verbose
if mode == "verbose":
    for entry in entries:
        print(f"    {glyph} {entry.name}  {context}")

if mode == "json":
    print(json.dumps(envelope, indent=2))
    return

if show_summary:
    print(banner("summary"))
    # ...

if has_action_needed:
    print(banner("needs attention"))
    # ...

print(banner("done"))
print(f"  {mode_badge(args.dry_run)}  {dim('elapsed:')} {elapsed_str(time.monotonic() - t_start)}")
if mode == "default" and changed:
    print(f"  {dim('→ details:')} {dim(f'rerun with --verbose to list the {changed} changes')}")
```

Suppress `next_hint()` in `quiet` and `json` modes — it corrupts parseable streams and adds noise quiet readers don't want.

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

Unknown noun or verb errors are part of discovery. Lead with the error, then show the smallest useful recovery hint. If the dispatcher immediately prints a recovery listing, print the error and listing on the same stream so ordering is deterministic in terminals, logs, and test capture. For most dispatchers, stdout is acceptable here because the user asked for recovery-oriented help, not machine-readable output.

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

Use full listings in `--verbose`, structured complete listings in `--json`, and only the title/summary plus `done` in `--quiet` for status commands. For commands with errors or drift, `--quiet` should still include `needs attention` plus `done`.
