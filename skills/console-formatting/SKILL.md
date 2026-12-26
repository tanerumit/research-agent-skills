---
name: console-formatting
description: >
  Use when designing or changing CLI terminal surfaces (Python or shell), or
  designing or reviewing a command contract in any language: arguments,
  subcommands, help, exit codes, configuration precedence, automation
  behavior, or compatibility. Trigger when console output changes: banners, regions, headers, indentation,
  glyphs, colors, responsive tables, --verbose/--quiet/--json modes, progress
  bars, errors, summaries, or next-step hints. For material layout changes,
  define the affected layout and representative states; use an interactive
  preview when it improves review or avoids expensive iteration.
theme: software
version: v0.18.0
---

# Console formatting

## Scope

The house style for command-line output, the self-contained `console.py` module that implements its primitives, and the command contract behind any CLI. Applied across the commands of a project, and across sibling projects, it makes their output read interchangeably.

Three subjects, each with its own reference:

- **The command contract**, in any language: arguments, subcommands, help, exit codes, streams, configuration precedence, unattended behaviour, and compatibility. Settle it before presentation.
- **The visual style**: one preset per command tree, with fixed tokens for hierarchy, spacing, width, colour, and glyphs.
- **The module**: the helpers in `console.py`, and how to vendor or port it.

## Non-Goals

- Library code and Jupyter output. This skill is about terminal output.
- A one-off script whose whole output is two lines.
- Styling machine-readable output. Emit `--json` and let consumers parse it.
- Persistent full-screen, focusable, or resize-reactive interfaces: a TUI framework. This skill covers one-shot and streaming output, including progress that redraws one line.
- General Python implementation: `python-discipline`.

## Anchors

These hold in every command. `references/style.md` is the authority for all of them; where an older example in another reference differs, the style reference wins.

1. **Indent ladder:** columns 0, 2, 4, 6, with evidence at 8 at most. Indentation is semantic.
2. **One glyph vocabulary per command:** diff glyphs (`+ ~ = -`) for an action that reports change, status glyphs (`✓ ○ ↑ ⚠ ✗`) for a report that keys rows by state. Structural glyphs (`▸ ▌ · ─ →`) and every ASCII fallback are in `references/colour-and-glyphs.md`.
3. **Width cap:** content wraps at `content_width()`, which is the terminal width capped at 92. `CONSOLE_MAX_WIDTH` overrides the cap for the whole tree.
4. **One preset per command tree:** `plain` by default, `bar` as the tree-wide alternative. The tree's shared formatter owns composition; commands supply facts and semantic roles.
5. **Text roles:** identities are blue (`identity()`), category labels and details are gray (`category()`), headings are neutral bold, and state lives in a marker or state cell. A role does not change with depth or with the row's state.
6. **Four output modes:** default, `--verbose`, `--quiet`, and `--json`. They change how much of one run is printed, never what the command does.
7. **One verdict, stated once,** and `Needs Attention` leads a run that has a problem.
8. **Two surfaces:** `--help` stays argparse-native with an `examples:` epilog; run-time output uses bold Title Case region headings.

## Procedure

1. **Settle the command contract** when arguments, exit codes, streams, or machine output are new or changing: `references/command-contract.md`.
2. **Inherit the tree's style.** Find the project's shared formatter and its recorded preset. For a new tree start with `plain`. Record an intentional deviation once, beside the preset choice.
3. **Decide what the command shows.** Classify it as an action, a report or status command, or a dispatcher, and apply the editorial rules: diff-first output, a calm no-op, an honest unit of change. `references/design-principles.md`.
4. **Write a layout contract in proportion to the change.**
   - A new command, command tree, output mode, or multi-phase hierarchy: write the full contract from `references/design-principles.md` § Writing the layout contract before editing output code. It maps each visible element to a semantic role and a parent, then to the preset's styling.
   - A revision of an existing surface: map only the affected rows to their roles, in a few lines.
   - A wording-only correction: inspect the affected output. No contract is needed.
   - Use `ui-mockups` for an interactive preview when it is clearly cheaper than iterating on the real command, such as for a slow run, or when the user asks for one. Start from `ui-mockups/assets/terminal-preview.html` when its controls fit the review. A preview adds no approval gate. Honour any review the user explicitly requests.
5. **Choose regions and shape:** `references/layout-regions.md` for tiers, archetypes, ordering, and the region catalogue; `references/layout-command-shapes.md` for status reports, modes, routers, dispatchers, and patterns such as empty states and errors.
6. **Implement with the module's helpers** through the shared formatter: `references/module.md`. For tables, assign column roles first: `references/table-semantics.md`. For a slow phase, add a progress bar: `references/progress.md`.
7. **Verify** with the checks below.

## Verification

- Compare the edited command with a sibling on the same preset: headings, spacing, marker meaning, wrapping, and where the verdict sits.
- Check text roles by role, not by position: blue primary identity, gray supporting text, and state colours, including in help, table cells, legends, and wrapped or stacked continuations.
- Exercise the modes the change affects. Broaden to all four when shared rendering or mode behaviour changed.
- `--json` emits machine-readable output with no banners, colour codes, or glyphs.
- Errors carry action-oriented text and show the failing input.
- Long paths, empty states, and summary totals wrap and align correctly.
- When layout or wrapping changed, render aligned and tabular surfaces at wide, typical, and narrow widths (for example 120, 80, and 50 columns) and on both sides of any breakpoint. Compact and stacked fallbacks keep identity, state, verdict, and fix instructions.
- Where a layout contract or preview was used, the output matches it, and any structural difference is explained.

## Output

Name the regions, modes, and helpers used. For a new surface, give the layout contract before implementing, with the preview link and chosen variant when one was used. State which mode and width checks were skipped and the remaining risk. Include command output only where it demonstrates the formatting.

## The module

`console.py` is self-contained standard-library Python. Copy it into a consumer's command-scripts directory and follow the layout convention. Before vendoring, checking a copy for drift, or porting to a shell or other language, load `references/module.md` § Vendoring and porting.

Invariant: `console.__version__` moves in the same change as this skill's `version:`, even when the release touches no code. Treat a copy with no `__version__` as stale.

## References

- Settling arguments, exit codes, streams, configuration precedence, unattended behaviour or machine output, or judging whether a change breaks callers: `references/command-contract.md`
- Choosing a preset, settling a visual rule, or comparing a family of commands: `references/style.md`
- Picking a colour, glyph or ASCII fallback, rendering a path, or restyling a child command's output: `references/colour-and-glyphs.md`
- Deciding what a command should show, writing the layout contract, or migrating an existing command: `references/design-principles.md`
- Choosing tiers, regions and their order, or designing a help page: `references/layout-regions.md`
- Laying out a status report, output mode, multi-phase router, dispatcher, empty state, findings list, error, next hint or `--json` output: `references/layout-command-shapes.md`
- Printing a table, or fitting one to a narrow terminal: `references/table-semantics.md`
- Showing progress for a slow phase: `references/progress.md`
- Calling the module's helpers, choosing a width, or vendoring or porting the module: `references/module.md`
- Tracing a cited source: `references/bibliography.md`
- Demonstrating or checking the bundled preset: `assets/preset-preview.html` and `scripts/check-preset-preview.cjs`
