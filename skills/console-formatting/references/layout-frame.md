# Layout — the frame

Surfaces, heading hierarchy, indentation, and line width: the skeleton every command's output hangs on. Read before laying out a new command's page.

## Two surfaces: help-time and run-time


A CLI has two output surfaces, and they follow different rules:

- **Help-time** — what `--help` prints. Static, argparse-rendered. Keep it lean: let argparse own `usage:` and `options:`, and add only the one thing argparse can't — concrete `examples:`. Covered in **Help-page layout** directly below.
- **Run-time** — what the command prints while it executes. Dynamic, hand-rendered with the region menu and the strict anchors (heading hierarchy, indent ladder, glyphs). The rest of this file covers the run-time surface.

**Run-time group / region headings are bold Title Case, no decoration** — the group-heading style of `codex doctor` (`Environment`, `Configuration`, `Background Server`). Nested labels one level deeper stay lowercase: sub-section labels (`inputs:`, `flags:`) keep their trailing colon, and subject / check names (`▸ web-app`, `system`) read lowercase, exactly as codex renders its check names under a Title-Case group. **Help-time headers are the exception** — they are argparse's own, rendered lowercase with a trailing colon (`usage:`, `options:`, and the `examples:` epilog) — because restyling argparse's headers fights the framework for no gain and surprises users who already know argparse help. So: Title Case at run time, argparse-lowercase at help time.

## Help-page layout


The canonical leaf-command `--help` is three parts, top to bottom:

1. **`usage:`** — argparse-generated. Don't hand-write it.
2. **`options:`** (and `positional arguments:`) — argparse-generated from your `add_argument` calls. Give each flag one short help string; let argparse align and wrap the column.
3. **`examples:`** — the one hand-built block. A lowercase header matching argparse's own `options:` / `positional arguments:`, so the whole page reads uniformly. Concrete, copy-paste invocations, each with a short trailing comment. Build it with `examples_epilog(*lines)` and pass `formatter_class=argparse.RawDescriptionHelpFormatter` so the header survives argparse's reflow.

```
usage: tool [-h] [--dry-run] [--verbose] [--json] [target]

Regenerate state for the named target.

positional arguments:
  target         item to process (default: all)

options:
  -h, --help     show this help message and exit
  --dry-run      preview only, no writes
  --verbose      list every per-item action
  --json         machine-readable output

examples:
  tool                     run on the default target
  tool path/to/item        run on one item
  tool --dry-run           preview only
  tool --json              machine-readable output
```

A leaf command already declares all its flags to argparse, so `usage:` / `options:` are free, always correct, and familiar — the only gap is worked examples, so fill exactly that and nothing more. Reserve the hand-built region treatment (`usage` / `groups` / `verbs`) for **dispatcher landing pages** — navigation surfaces argparse can't render — under **Multi-command dispatchers**. The `examples:` epilog's content rules live in §8.

## Run-time layout


Run-time output follows an **escalation ladder** (see **The escalation ladder** below): start from almost nothing and add a region only when it answers a question the reader has *right now*. Most commands live at tier 1; reserve the full region menu for genuinely complex tools.

What stays constant at every tier are the **strict anchors** — get these right and CLIs across a project read interchangeably:

| | Strict | Flexible |
| - | - | - |
| Heading hierarchy (section vs region) | ✓ | |
| Indent ladder (col 0 → 2 → 4 → 6) | ✓ | |
| Diff glyphs (`+ ~ = - x !`) for action, status glyphs (`✓ ○ ↑ ⚠ ✗`) for report — one vocabulary per command — and colour mapping | ✓ | |
| Region styling (`bold` Title Case, no decoration) for any region you name | ✓ | |
| Naming and meaning of canonical regions (`Description`, `Settings`, `Summary`, `Needs Attention`, `Done`, `examples:`) | ✓ | |
| Which canonical regions a given command emits | | ✓ |
| Their relative order (when used, follow the example order) | partial | partial |
| Custom region names for command-specific phases | | ✓ |

The combination makes a long report scannable: the reader's eye hops between section markers and region headings, while the indent ladder and glyph vocabulary show nesting and per-item state at a glance.

## Heading hierarchy


Hierarchy is carried by exactly three signals — heading style, the indent ladder, and weight (bold vs dim). Five levels, mapping roughly to H1/H2/H3/body:

- **Section** (≈H1, col 0) — `section_banner(label)` → bold Title Case, no decoration; pair with a full-width `rule()` above the phase for a hard break. Higher-level phase markers only — a router bracketing each subcommand, a final aggregate region. Blank line above and below.
- **Region / group** (≈H2, col 0) — `banner(label)` → **bold Title Case**, no decoration, matching a `codex doctor` group heading. Each named region a command emits, canonical (`Settings`, `Summary`) or command-specific (`Plan`, `Execute`). Blank line above, none below.
- **Subject / check** (≈H2, col 2) — `▸ name` (the `▸` cyan, the name bold) for a named subject in an action listing, or `check_row(state, name, …)` for a health check in a status report. Either way the name reads **lowercase** — like a codex check name under its Title-Case group. Trailing meta / summary is column-aligned across siblings. Blank line above and below a `▸` subject.
- **Sub-section** (≈H3, col 2) — a `bold` **lowercase** label with a trailing colon (`inputs:`, `flags:`, `agents:`), for labelled groups inside a region; or a `detail_row(key, value)` at col 6 under a check.
- **Item / sub-item** (body, col 4 / col 6) — glyph-prefixed entries: `<glyph> <bold name>  <dim reason>`.

Region and subject share `≈H2` but never collide: a region heads at col 0 in Title Case with no marker, a subject sits at col 2 in lowercase behind a `▸` (or a status glyph). Plain commands emit only regions; multi-phase routers wrap each phase in a section and may add a final aggregate section.

### Header-style profiles — pick one per command tree

The section level has **two endorsed profiles**. A command tree picks exactly **one** and applies it to every section — never mix profiles within a tree.

| Profile | Form | Colour | Helper | Status |
| ------- | ---- | ------ | ------ | ------ |
| `section_banner` | `Title Case` heading (+ optional `rule()` above) | none (bold) | `section_banner()` in `console.py` | **canonical default** |
| `bar` | `▌ UPPERCASE` | cyan bar + bold label | hand-rolled by the consumer | endorsed alternate |

`section_banner` is the canonical default and the only one `console.py` ships — a plain bold Title-Case heading, matching the way `codex doctor` demarcates zones with headings and full-width rules rather than boxed banners. The `bar` profile is a real, endorsed alternate — not experimental — but it is **not** a shared helper: the brain's `agent-system` router hand-rolls it (`cyan('▌') + bold(label.upper())`) locally. To adopt `bar` for a tree, hand-roll the same one-liner there; to make it the global default you would flip every tree. Until then, a new command tree uses `section_banner` unless it deliberately opts into `bar`.

## Indent ladder


A simple, monotonic ladder. Headers sit at column 0; everything that belongs *under* a header indents at least one level.

| Level | What | Column |
| ----- | ---- | ------ |
| 0 | Section / region heading | 0 |
| 1 | Region body, subject heads (`▸ name`), sub-section labels (`inputs:`, `flags:`, `agents:`) | 2 |
| 2 | Items under a sub-section, glyph-prefixed entries | 4 |
| 3 | Sub-items, nested drift entries | 6 |

The ladder is the only structural signal once `━━` decoration is stripped. Keep it strict: don't print body lines at column 0, and don't let sub-section bodies share a column with their label.

## Line width — wrap content at `content_width()`


Flowing **content** — wrapped name lists, prose, fitted paths — targets `content_width()` = `min(terminal, 92)`, not the raw terminal width. On a wide terminal a long line then **wraps to multiple lines** (with a hanging indent) or middle-truncates, instead of sprawling edge to edge where the eye loses the row. Override the `92` cap with `CONSOLE_MAX_WIDTH`; a narrower terminal still wins.

- **Flows → `content_width()`**: anything whose length varies run-to-run — `name_list()` inventories, `wrap()`ed prose, `fit_path()` paths. These all already route through it; new content should too.
- **Spans → `term_width()`**: layout sized to the *window* — section rules (`─` × `min(term_width()-2, 52)`), full-width tables. These stay at the live terminal width.

Rule of thumb: if you're about to pass `term_width()` to a wrap/truncate budget, use `content_width()` instead. Reach for `term_width()` only when a line is meant to span the whole window.

## Indent ladder — quick reference


The ladder is the only structural signal once `━━` decoration is stripped. Keep it strict.

```
rule() + section_banner                 ← col 0, ─ rule then bold Title Case
                                        ← blank line
Region Heading                          ← col 0, bold Title Case
  sub-section: or body line             ← col 2 (lowercase)
    item or detail                      ← col 4
      sub-item                          ← col 6
```

Common bugs to avoid:

- Sub-section labels at col 0 (looks like a heading).
- Body lines flush left under their heading (no nesting cue).
- Drift / per-kind blocks at the same indent as the region they belong to.

---
