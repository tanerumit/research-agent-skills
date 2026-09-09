---
name: console-formatting
description: >
  Use when designing Python CLI terminal surfaces.
  Trigger when adding banners, regions, indentation, glyphs, colors,
  responsive tables, --verbose/--quiet/--json behavior, progress bars,
  errors, summaries, or next-step hints. Invoke when a command needs
  consistent human and machine-readable output.
theme: tooling-cli
version: v0.12.0
---

# Console formatting

## Scope

Terminal-output conventions for Python CLIs and the self-contained `console.py` module that implements them. The look is modelled on `codex doctor` — a `Name v… · platform` title line, bold Title-Case group headings, glyph-keyed check rows over indented key/value detail, full-width rules, one colour discipline. Apply the same patterns across every command in a project (or across sibling projects) and the surfaces read interchangeably.

A CLI has two output surfaces, each with its own rules:

- **Help-time** (`--help`) — lean and argparse-native. Let argparse render `usage:` and `options:`; add an `examples:` epilog (`examples_epilog()` + `RawDescriptionHelpFormatter`) of concrete copy-paste invocations, its lowercase header matching argparse's own. Reserve hand-built region pages for dispatcher landings.
- **Run-time** — an escalation ladder keyed to an **archetype** (trivial / simple / contextual / report-or-router / status / dispatcher): default to a lean core (`Summary` + `Needs Attention` + `Done`) and add `Settings` / `Steps` / `Description` only when earned. On a problem run `Needs Attention` **leads** so the fix is scroll-free, and the verdict is stated once — a top headline, or the tally line for a status command.

Five anchors hold at every tier, and a task that touches any of them loads the reference that owns it:

- **Indent ladder** — col 0 → 2 → 4 → 6 (`layout-frame.md`).
- **Two glyph vocabularies, one per command** — diff (`+ ~ = -`) for an action command reporting change, status (`✓ ○ ↑ ⚠ ✗`) for a report or status command keying rows by state — plus the structural glyphs (`▸ ▌ · ─ →`) and their ASCII fallbacks (`colour-and-glyphs.md`).
- **Content-width cap** — flowing content wraps at `content_width()` = `min(terminal, 92)`, overridable via `CONSOLE_MAX_WIDTH` (`layout-frame.md`).
- **One section profile per command tree** — Title-Case heading over a `rule()` is canonical, `▌` bar the alternate (`api-core.md`).
- **Four output modes** — `default` / `--verbose` / `--quiet` / `--json` (`layout-command-shapes.md`).

Run-time group and region headings are **bold Title Case** with no decoration; nested subject or check names and sub-section labels (`inputs:`, `flags:`) one level deeper stay lowercase. Help-time headers are the exception — they carry argparse's trailing lowercase colon (`usage:`, `options:`, `examples:`).

Mechanics are necessary but not sufficient — a command can follow every layout rule and still be exhausting to live with. The **editorial** layer (diff-first defaults, a calm no-op, an honest unit of change, a once-stated verdict, colour that carries the delta) is codified in `references/design-principles.md`.

## When to use

- Use when writing a new styled Python CLI — a single command, a subcommand of a larger dispatcher, or a one-off operator script that another person will run.
- Apply when refactoring an existing CLI whose output is a wall of unstyled `print()` lines.
- Use across a related set of commands (or across sibling projects) so the surfaces feel uniform.

## Non-Goals

- Skip for library code or Jupyter output — this skill is about *terminal* output.
- Skip one-off scripts whose entire output is two lines.
- Avoid styling machine-consumable output by default; emit `--json` and let consumers parse it.
- Use a framework-specific TUI skill for persistent full-screen, focusable, or
  resize-reactive multi-pane interfaces. This skill covers one-shot and
  streaming CLI output, including progress that redraws a single line.

## Layout contract before implementation

For every new or materially revised run-time surface, provide a compact layout
overview and styling plan before editing output code. Scale the contract to the
change: map only the affected subtree for a small refinement; map the full
command for a new CLI or multi-phase router.

1. Classify the command as action, report/status, or dispatcher and name the
   output modes and representative states that matter.
2. Map each visible element to its semantic type: H1 section/phase, H2
   region/subject, H3 subsection/operation, body paragraph/row, attention or
   error block, receipt/footer, or machine envelope.
3. Propose styling for each mapped element: helper/shape, indent, marker,
   weight/case, colour meaning, spacing/wrapping, and metadata placement.
4. Show a short plain-text preview of the default clean and problem states;
   add a changed-state preview only when its structure materially differs.
5. Check that every line has one parent, adjacent levels are visually distinct,
   each glyph has one meaning, the verdict appears once, and timing sits on the
   row that owns the measured work. Then implement.

When collaborating with a user, show the overview and styling plan before
coding. For an autonomous task, record the same compact contract in the working
plan or commentary. Before writing the contract, read
`references/layout-contract.md` for the per-step templates, the coherence gate,
and the checklist for migrating an existing command onto one.

## References

Load one when its question comes up, not before.

**Deciding what to show**

- "what should this command *show*?" / "diff-first or full state?" / "act vs report?" / "why does my output feel exhausting, chatty, or dishonest?" / "calm no-op?" / "honest unit of change?" / "verdict?" / "group a long list?" → `references/design-principles.md`
- "how do I write the layout contract?" / "styling plan before implementation?" / "how do I bring an existing command in line?" → `references/layout-contract.md`
- "which archetype?" / "has this command earned more output?" / "what order do the regions go in / reader-first / where does the verdict go?" → `references/layout-choosing.md`

**Laying out the page**

- "help-time vs run-time?" / "Title Case or lowercase heading?" / "what should `--help` look like?" / "section vs region vs subject?" / "indent ladder?" / "line width?" → `references/layout-frame.md`
- "what goes in settings / summary / needs attention?" / "done recap?" / "per-entry body lines?" / "examples epilog?" → `references/layout-regions.md`
- "status or doctor command layout (the codex-doctor grid)?" / "verbose / quiet / json modes?" / "multi-phase router summary?" / "dispatcher landing and error paths?" → `references/layout-command-shapes.md`
- "empty state?" / "findings list?" / "actionable error?" / "next-hint after success?" / "`--json` discipline?" / "anti-patterns?" → `references/layout-patterns.md`
- "responsive table?" / "narrow terminal?" / "full, compact, or stacked layout?" / "structural breakpoint?" / "what survives degradation?" → `references/responsive-layouts.md`

**Calling the module**

- "what does the module expose?" / "how do I import?" / "`banner` vs `section_banner` / which header profile?" / "`pad` / `warn`?" → `references/api-core.md`
- "`term_width` / `content_width` / `wrap` / `hang` / `bullet` / `name_list`?" / "`check_row` / `detail_row` / `status_tally` / `report_title` / `rule` / `hint_footer`?" → `references/api-helpers.md`
- "which colour for X?" / "status glyphs vs diff glyphs?" / "ASCII fallback?" / "restyling a child command's captured output?" / "how do paths render?" → `references/colour-and-glyphs.md`
- "how do I add a progress bar?" / "`ProgressBar` / `progress_supported` / `line_reset`?" / "interleave bar with error lines?" / "a logging handler or another process writes over my bar?" / "bar vs `--verbose`?" / "non-TTY fallback?" → `references/progress.md`

## Verification

- Confirm the implemented output matches the pre-code layout contract; explain
  any structural deviation instead of letting styling drift during coding.
- Exercise default, `--verbose`, `--quiet`, and `--json` modes when the command supports them.
- Confirm `--json` emits machine-readable output without banners, color codes, or human glyphs.
- Check errors include action-oriented text and do not hide the failing input.
- Inspect long paths, empty states, and summary totals for wrapping or misleading alignment.
- Render aligned or tabular surfaces at representative wide, typical, and
  narrow widths (for example 120, 80, and 50 columns), plus both sides of any
  explicit structural breakpoint. Confirm compact and stacked fallbacks retain
  identity, state, verdicts, and fix instructions.

## Output

- Before implementation, provide the semantic layout overview, styling plan,
  and representative plain-text preview for new or materially revised surfaces.
- Name the regions, modes, and helper functions used in the revised CLI surface.
- Report screenshots or command outputs only when they materially demonstrate formatting behavior.
- Hand off general Python implementation issues to `python-discipline`.
- Use `skill-maintenance` for future score-only reviews, behavioral checks, or remediation backlogs for this skill.
- State skipped mode checks and residual risk.

## Vendoring into another project

`console.py` is self-contained — pure stdlib, no relative imports. Drop the file into the consumer project's command-scripts directory and import directly:

```python
from console import (
    __version__,
    USE_COLOR, USE_VT, USE_ASCII,
    banner, section_banner,
    green, yellow, red, cyan, magenta, dim, bold, glyph, status_glyph,
    report_title, rule, check_row, detail_row, status_tally, hint_footer,
    fmt_path, relto, fit_path, show_path,
    term_width, content_width, wrap, hang, bullet, name_list,
    mode_badge, elapsed_str, output_mode_from_args,
    cli_error, examples_epilog, next_hint, warn, pad,
    ProgressBar, progress_supported, line_reset,
)
```

This mirrors the public API enumerated in `references/api-core.md`; nothing documented there is omitted. `USE_COLOR` and `term_width` can also be referenced as module attributes (`console.USE_COLOR`, `console.term_width()`) when the consumer prefers not to bind them at import.

**Check the copy for drift before editing a consumer's console surface.** `console.__version__` records the release the copy came from; compare it against this skill's frontmatter `version:`. Treat a copy with **no `__version__`** as stale rather than unknown — it predates the marker, so it is older than every version carrying one.

Drift here is silent by construction: an old copy keeps working while missing helpers this skill's guidance already assumes, so the consumer hand-rolls what upstream provides (a duration formatter, prose wrapping) or writes against a shape that has since changed. Re-copy when the versions disagree.

**Maintaining this skill: move `console.__version__` in the same change that moves the frontmatter `version:`, even when the release touches no code.** They are two halves of one marker held in separate files, so a release that moves only one publishes a copy reporting the wrong provenance — and consumers then compare against a number this skill never released. `v0.11.0` shipped that way on 2026-08-22 and the marker sat three days behind. If the consumer already manages vendored skills through a sync mechanism, point it at the skill's upstream and let the sync tool pin a commit.

**Env-var overrides** are namespaced under `console.ENV_PREFIX` (default `CONSOLE_`): `CONSOLE_ASCII` forces ASCII glyphs, `CONSOLE_MAX_WIDTH` sets the content-width cap. A vendoring project that wants its own brand sets `ENV_PREFIX = "MYAPP_"` in one place and every override re-namespaces. The cross-tool standard `NO_COLOR` is honoured unprefixed.

Either way, follow the layout convention so commands across projects look interchangeable.

### Porting to a non-Python surface

A consumer whose entry point is a shell function, Makefile, or Node script cannot import `console.py`, and a language boundary is exactly where "commands across projects look interchangeable" breaks. Hand-port the conventions when the surface must run **without a Python dependency available** — a shell function that works before any environment is activated — or is invoked interactively often enough that interpreter start-up is felt. Otherwise put a Python front door in front of it and keep one implementation.

When porting, cap the port and make it detectable:

- **Port only the primitives that the surface actually renders** — typically the colour wrappers, the one glyph vocabulary it keys rows with, a width cap, and a pad helper that measures *visible* width. Re-implementing the module wholesale acquires the maintenance cost vendoring exists to avoid.
- **Stamp the source version** in a comment (`# mirrors console.py <version>`), so drift is detectable the way `__version__` makes it detectable for a vendored copy, and re-check the port when this skill's `version:` moves.
- **Carry the semantics, not the API.** What must survive is the indent ladder, one glyph vocabulary per command, colour that carries meaning, and the content-width cap; helper names should follow the host language's conventions.
- **Reproduce both degradation axes.** A hand port gets neither for free, so implement the `NO_COLOR` check and the ASCII fallback explicitly, and exercise both.
