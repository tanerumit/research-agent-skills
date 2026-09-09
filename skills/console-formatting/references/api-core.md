# `console` API — core

The module's public surface and its heading, padding, and warning primitives. Read when writing or reviewing a call into `console.py`.

## Public API


```python
from console import (
    __version__,                                        # str — the skill release this copy came from
    USE_COLOR,                                          # bool, evaluated once at import
    USE_ASCII,                                          # bool — glyphs degrade to ASCII
    green, yellow, red, cyan, magenta, dim, bold,       # str → ANSI-wrapped str
    glyph,                                              # ch → ASCII fallback when USE_ASCII
    status_glyph,                                       # state → coloured ✓ ○ ↑ ⚠ ✗ (→ [ok] [--] [up] [!!] [XX])
    fmt_path,                                           # Path → shortest readable form
    relto,                                              # (Path, base) → posix-relative
    warn,                                               # print "! <msg>" in yellow
    pad,                                                # (text, width, color=None) → padded then coloured

    # Heading hierarchy
    banner,                                             # str → bold Title Case (group / region heading)
    section_banner,                                     # str → bold Title Case, auto-cased (router phase heading)

    # Status / diagnostic report layout (modelled on `codex doctor`)
    report_title,                                       # (name, version, platform) → "Name v… · platform"
    rule,                                               # (width=None) → full-width "─ … ─" separator
    check_row,                                          # (state, name, summary) → "  <glyph> <name>  <summary>"
    detail_row,                                         # (key, value) → "      <key>  <value>"
    status_tally,                                       # (counts, verdict=None) → "17 ok · 1 idle · 0 fail  ok"
    hint_footer,                                        # (pairs) → dim grid of "<flag>  <desc>" mode hints

    # Higher-level convention helpers
    term_width,                                         # () → adaptive terminal width (full)
    content_width,                                      # () → min(terminal, 92) — wrap target for content
    wrap,                                               # (text, indent="", …) → prose filled to content_width()
    hang,                                               # (head, tail, head_w=None) → fixed head + wrapped tail
    bullet,                                             # (marker, text, indent=4) → "<indent><glyph> <msg>" finding
    name_list,                                          # (label, names, …) → " · "-joined list, wrapped
    fit_path,                                           # (str, reserve=30) → middle-ellipsis truncation
    show_path,                                          # (Path, reserve=30) → fit_path(fmt_path(p))
    mode_badge,                                         # (dry_run) → "[dry-run]" / "[apply]"
    elapsed_str,                                        # (seconds) → "420ms" / "3.2s" / "1m12s"
    output_mode_from_args,                              # (args) → "json" / "quiet" / "verbose" / "default"
    cli_error,                                          # (action, reason, hint=None) → canonical error block
    examples_epilog,                                    # (*lines) → "examples:" argparse epilog (matches options:)
    next_hint,                                          # (text) → "→ next: <text>" line
)
```

`USE_COLOR` is `False` when stdout is piped, when `NO_COLOR=1`, or when the Windows console can't enable ANSI. All wrappers degrade to plain text in that case — never assume colour for parsing.

`USE_ASCII` is a separate, independent axis: `True` when `CONSOLE_ASCII` is set or stdout's encoding can't represent the glyph vocabulary (`✓ ○ ↑ ⚠ ✗ ▸ · ─ → …`). `glyph(ch)` returns the ASCII fallback (`> | - -> x`) when `USE_ASCII`, the glyph unchanged otherwise. The **status** glyphs (`✓ ○ ↑ ⚠ ✗`) degrade through `status_glyph()` to their bracketed forms (`[ok] [--] [up] [!!] [XX]`) rather than through `glyph()` — see *Status glyphs* below. `console.py` already routes its own glyphs through it; wrap any glyph you emit directly — `cyan(glyph("▸"))`, not `cyan("▸")` — so it degrades instead of becoming `?` on a non-UTF-8 console. Under the brain dispatcher (stdout reconfigured to UTF-8 before import) `USE_ASCII` is `False`.

**An incapable stdout degrades; it does not kill the run.** When the encoding probe fails, the module also reconfigures `sys.stdout` / `sys.stderr` with `errors="replace"` at import. `USE_ASCII` covers the glyphs the module emits, and nothing covers a command's own prose — an em dash in a verdict, a curly quote in a hint — so without this a `print()` of ordinary text raises `UnicodeEncodeError` and ends the process mid-report. The stream keeps its own encoding, so a capable console is untouched; a narrow one loses a character instead of the run. A stream that cannot be reconfigured (a capture object) is skipped silently.

**`__version__` is the vendoring drift marker.** It matches the skill's frontmatter `version:`; compare a vendored copy against it before editing that consumer's console surface, and read a missing attribute as *older than every version that has one*. See *Vendoring into another project* in `SKILL.md`.

**Never name a local variable `glyph`.** It is a natural name for a per-row state marker (`glyph = green("+")`), but assigning it makes `glyph` function-local and shadows the import — every `glyph()` call in that scope then raises `UnboundLocalError`, and a call that runs only on a rare branch (a failure, a conversion) stays latent until that branch fires. Name the local `state_glyph` / `marker` instead. Two traps that compile cleanly and only fail at runtime: this shadow, and a missing `glyph` import (e.g. when adding the wrap to a file whose `from console import (` line carries a trailing comment). `py_compile` catches neither — verify with an AST/import check or by actually running the branch, not just compiling.

## Headings — `banner` vs `section_banner`


Both render **bold Title Case with no decoration**, matching the group headings of `codex doctor` (`Environment`, `Background Server`). Two helpers for two nesting levels:

- **`banner(label)`** → `bold(label)`. Use for every group / region a command emits — `Description`, `Steps`, `Settings`, `Summary`, `Needs Attention`, `Done`. Sits at column 0; all content underneath indents at least one level (2 spaces). **Pass a Title-Case label** — the helper renders the label verbatim (it does *not* transform it), so a dynamic heading carrying a path or a `step n/m` tail is never mangled; capitalise the leading fixed word yourself. (The help-page `examples:` epilog is *not* a region — it uses `examples_epilog`, which keeps the lowercase trailing colon to match argparse's own `options:` header.)
- **`section_banner(label)`** → `bold(_titlecase(label))`. For a higher-level phase marker in a router bracketing each phase of a multi-step run, or a final aggregate region. Unlike `banner()` it Title-Cases the label for you, because a phase marker is always a name safe to capitalise. Pair it with a full-width `rule()` above the phase when the run needs a hard visual break; surround with blank lines for breathing room.

The two distinguish on nesting and casing, not decoration (`section ⊃ regions`):

| Level   | Helper           | Rendering        | Casing            | Indent |
| ------- | ---------------- | ---------------- | ----------------- | ------ |
| Section | `section_banner` | bold, no rule    | auto Title Case   | col 0 |
| Region  | `banner`         | bold, no rule    | Title Case (caller's) | col 0 |

The alternate `bar` profile (`▌ UPPERCASE`, cyan) is **not** a helper — consumers that want it hand-roll `cyan('▌') + bold(label.upper())` locally. A command tree picks one section profile and never mixes; see `layout.md` → *Header-style profiles*.

See `layout-choosing.md` and `layout-regions.md` for which regions a command should emit, in which order, and where each helper goes.

## `pad(text, width, color=None)`


Pad plain text to `width` visible columns, then optionally apply a colour wrapper. Use this for any column whose cells are colour-wrapped — labels in `inputs:` / `flags:`, state cells, glyph-prefixed names — so columns line up regardless of which colour each row uses.

```python
print(f"    {pad('mode', 10, dim)} {pad('hifi', 8, green)}  {dim(note)}")
```

**Why this exists.** Format-spec widths (`f"{green('hifi'):<8}"`) count the ANSI escape bytes against the column, so the visible cell shrinks by ~9 chars per colour. When a section mixes colours (green/yellow/red/dim) the rows go out of alignment in the terminal even though they look correct in piped output. Always pad first, colour after.

## `warn(msg)`


Prints `! <msg>` with the `!` in yellow. Use for inline soft-warnings during a run (e.g. "manifest item not found on disk — skipped"). For per-entry skip / failure lines inside a body section, use the `-` / `x` glyph instead — see `layout.md`. For larger warning blocks (e.g. "this skill is marked inactive"), open a dedicated `NOTICES` region via `banner("notices")` and use the `!` glyph for each entry.
