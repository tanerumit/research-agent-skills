# The `console` module

The public surface of `console.py`, its helpers, and how to vendor or port it. Read when writing or reviewing a call into the module, or when copying it into another project. The helpers' docstrings in `console.py` are the reference for exact signatures.

## `console` API — core

The module's public surface and its heading, padding, and warning primitives. Read when writing or reviewing a call into `console.py`.

### Public API

```python
from console import (
    __version__,                                        # str — the skill release this copy came from
    USE_COLOR,                                          # bool, evaluated once at import
    USE_ASCII,                                          # bool — glyphs degrade to ASCII
    green, yellow, red, cyan, magenta, dim, bold,       # str → ANSI-wrapped str
    identity, category,                                 # text roles: blue (94) identity; gray category/detail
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

### Headings — `banner` vs `section_banner`

Both render **bold Title Case with no decoration**, matching the group headings of `codex doctor` (`Environment`, `Background Server`). Two helpers for two nesting levels:

- **`banner(label)`** → `bold(label)`. Use for every group / region a command emits — `Description`, `Steps`, `Settings`, `Summary`, `Needs Attention`, `Done`. Sits at column 0; all content underneath indents at least one level (2 spaces). **Pass a Title-Case label** — the helper renders the label verbatim (it does *not* transform it), so a dynamic heading carrying a path or a `step n/m` tail is never mangled; capitalise the leading fixed word yourself. (The help-page `examples:` epilog is *not* a region — it uses `examples_epilog`, which keeps the lowercase trailing colon to match argparse's own `options:` header.)
- **`section_banner(label)`** → `bold(_titlecase(label))`. For a higher-level phase marker in a router bracketing each phase of a multi-step run, or a final aggregate region. Unlike `banner()` it Title-Cases the label for you, because a phase marker is always a name safe to capitalise. Compose phase boundaries and spacing through the selected preset in `style.md`.

The two distinguish on nesting and casing, not decoration (`section ⊃ regions`):

| Level   | Helper           | Rendering        | Casing            | Indent |
| ------- | ---------------- | ---------------- | ----------------- | ------ |
| Section | `section_banner` | bold, no rule    | auto Title Case   | col 0 |
| Region  | `banner`         | bold, no rule    | Title Case (caller's) | col 0 |

`style.md` owns phase composition. `plain` uses a dim `rule()` followed by `section_banner()`; `bar` uses `cyan(glyph('▌')) + ' ' + bold(label.upper())`. Compose either once in the project's shared formatter, not in each command. Neither primitive alone enforces the complete preset.

See `layout-regions.md` and `layout-regions.md` for which regions a command should emit, in which order, and where each helper goes.

### `pad(text, width, color=None)`

Pad plain text to `width` visible columns, then optionally apply a colour wrapper. Use this for any column whose cells are colour-wrapped — labels in `inputs:` / `flags:`, state cells, glyph-prefixed names — so columns line up regardless of which colour each row uses.

```python
print(f"    {pad('mode', 10, dim)} {pad('hifi', 8, green)}  {dim(note)}")
```

**Why this exists.** Format-spec widths (`f"{green('hifi'):<8}"`) count the ANSI escape bytes against the column, so the visible cell shrinks by ~9 chars per colour. When a section mixes colours (green/yellow/red/dim) the rows go out of alignment in the terminal even though they look correct in piped output. Always pad first, colour after.

### `warn(msg)`

Prints `! <msg>` with the `!` in yellow. Use for inline soft-warnings during a run (e.g. "manifest item not found on disk — skipped"). For per-entry skip / failure lines inside a body section, use the `-` / `x` glyph instead — see `colour-and-glyphs.md`. For larger warning blocks (e.g. "this skill is marked inactive"), open a dedicated `Notices` region via `banner("Notices")` and use the `!` glyph for each entry.

## `console` API — helpers and report rows

Width, wrapping, hanging indents, bullets, name lists, and the status/diagnostic row builders. Read when composing output rather than emitting single lines.

This reference describes current helper behavior, including legacy styles. The preset owns target composition: its capped width applies to rules and tables as well as prose, and its semantic text colors may require consumer wrappers. Do not copy a helper's legacy styling as a competing preset definition.

### Higher-level helpers

These encode small output conventions on top of the primitives. Stateless, no third-party deps — drop them into any CLI that wants the same look.

#### `term_width(default=100)`

Returns terminal columns via `shutil.get_terminal_size((default, 24)).columns`, falling back to `default` on `OSError`. This is raw geometry; use the preset's capped content width for all composed output, including rules and tables.

#### `content_width()` — the wrap standard

`min(term_width(), 92)`. Use this cap for flowing content and composed rules/tables. Override `92` with `CONSOLE_MAX_WIDTH` (the prefix is `ENV_PREFIX`, neutral by default for vendoring); a narrower terminal still wins. Preserve required values when wrapping; path-shortening helpers are not permission to truncate identities.

#### `wrap(text, *, indent="", subsequent_indent=None, width=None)`

Fill prose to `content_width()`, returning a joined multi-line string with a hanging indent (`subsequent_indent` defaults to `indent`). Long unbreakable tokens (paths, slugs) are never split. The standard way to wrap prose — use it instead of bare `textwrap.fill` + `term_width()` so every command wraps at the same width.

#### `hang(head, tail, *, head_w=None, width=None)`

Render a fixed `head` immediately followed by `tail`, wrapping `tail` to `content_width()` with a hanging indent aligned under where `tail` begins — so a long tail (and any path it carries) never exceeds the cap. Pass `head_w` (the head's *visible* width) when `head` carries ANSI colour, since its byte length would overcount the indent. `tail` must be plain text; colour the head, not the wrapped body. The primitive for a `<fixed-label> <flowing-tail>` line (e.g. an audit `pair  NN%  tokens…` row).

#### `bullet(marker, text, *, indent=4, width=None)`

Render a `<indent-spaces><marker> <text>` finding line, wrapping `text` to `content_width()` with a hanging indent aligned under the message (not the glyph). `marker` is the already-coloured one-column glyph (`green('+')`, a severity glyph); `text` is the plain message. The canonical shape for a linter/audit finding — every finding line in the brain's linters routes through it so long `message: path` diagnostics wrap uniformly instead of sprawling.

#### `name_list(label, names, *, indent="  ", label_w=None, sep=" · ", label_color=bold, name_color=None)`

Print `label` then `names` joined by `sep`, wrapped to `content_width()` with a hanging indent aligned under the first name. Wraps on plain length and colours after, so ANSI never skews the column. `label_w` right-pads the label so sibling calls align their name columns; `name_color` is a `str→str` colour fn applied to every name. The canonical renderer for a labelled, comma/dot-joined inventory line.

#### `fit_path(path_str, reserve=30)`

Middle-truncate a path so a body line still fits. `reserve` is how many columns to keep free for trailing context to the right of the path. Filename is always preserved; the head segment and parent dir are kept when budget allows. Cap at `max(24, content_width() - reserve)` — so path-bearing lines respect the same width standard as wrapped text.

```
inbox/some-very-long-multi-word-filename-that-overflows-the-line.md
        ↓
inbox/…/multi-word-filename-that-overflows-the-line.md
```

#### `show_path(p, reserve=30)`

Convenience: `fit_path(fmt_path(p), reserve=reserve)`. Use this anywhere a `Path` appears in a body line.

#### `mode_badge(dry_run)`

Returns the canonical `[dry-run]` (bold yellow) or `[apply]` (bold green) badge. Place at the start of the `done` line so the user can see "am I about to write?" without reading every word. Pairs with `elapsed_str()` on the same line.

```python
print(banner("done"))
print(f"  {mode_badge(args.dry_run)}  {dim('elapsed:')} {elapsed_str(time.monotonic() - t_start)}")
```

#### `elapsed_str(seconds)`

Compact wall-time formatting. Sub-second runs render in ms (`420ms`); seconds with one decimal up to a minute (`3.2s`); minutes-and-seconds beyond (`1m12s`). Always short enough to share a line with `mode_badge()`.

Measure with `t_start = time.monotonic()` at the top of `main()` and `time.monotonic() - t_start` at the `done` line.

#### `output_mode_from_args(args)`

Resolves the argparse Namespace into a single mode label: `"json"`, `"quiet"`, `"verbose"`, or `"default"`. Precedence is `json > quiet > verbose > default` so the most restrictive mode wins when flags collide. Use this so each command can branch off one label instead of the full flag matrix.

```python
mode = output_mode_from_args(args)
if mode == "json":
    print(json.dumps(envelope, indent=2)); return
show_context = mode not in ("quiet", "json")
show_summary = mode != "quiet"
```

See `layout-command-shapes.md` § *Output modes* for the three-mode discipline (which regions appear / disappear at each level).

#### `cli_error(action, reason, hint=None)`

Writes a canonical action-oriented error block to stderr. Use instead of bare `stderr.write("foo: bar\n")` — the structured form is scannable and points the reader at a fix.

```
✗ build failed
  reason  config.yml has no `targets:` block
  → try:  add at least one target under targets:, or pass --config=other.yml
```

Always include a `hint` when there's a sensible command the user can paste. Omit when there genuinely isn't one.

#### `examples_epilog(*lines)`

Build an `examples:` `argparse` epilog. Each argument is one example invocation; they stack under a lowercase `examples:` header. Pair with `formatter_class=argparse.RawDescriptionHelpFormatter` so the header and lines render intact.

Note: the header is lowercase `examples:` to match argparse's own `options:` and `positional arguments:` section headers — on an argparse-rendered page, one uniform `header:` style reads cleaner than a decorated banner. It is rendered with `bold()`, mirroring how the brain help formatter bolds argparse's native headers: bold lowercase in a terminal, plain `examples:` when colour is off.

```python
parser = argparse.ArgumentParser(
    description="...",
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog=examples_epilog(
        "tool --flag             short description",
        "tool subcmd --dry-run   preview only",
    ),
)
```

Renders at the bottom of `--help` after the flag list.

#### `next_hint(text)`

Print `→ next: <text>` (cyan glyph + dim body) on its own line, preceded by a blank line. Use after a successful run to point the reader at the likely next command.

```
→ next: mytool verify --strict
```

A multi-command dispatcher can wire this automatically (using a per-command `next:` field in its command registry); standalone scripts call it directly at the end of `main()`. Suppress when the run is producing machine-readable output (`--json`, `--quiet`) so the hint doesn't corrupt parseable streams.

### Status / diagnostic report layout

Six helpers render the `codex doctor` report grid — a title line, glyph-keyed check rows over indented detail, a full-width rule, and a count tally. Use them for a **read-only status / health / diagnostic** command; an action command that reports change uses `banner()` regions + diff glyphs instead. `layout-regions.md` → *Status commands* covers when to reach for this shape and how the rows order on a problem run.

#### `report_title(name, version=None, platform_str=None)`

The first line of a report: `<Name> v<version> · <platform>`, name and version bold, ` · ` separators dim. Print it, then a blank line, then the first group.

```
Brain Doctor v0.5.0 · windows-x86_64
```

#### `rule(width=None, char="─")`

A full-width horizontal rule — the separator between the report's major zones (a notices callout, the body, the tally footer). Spans `content_width()` by default; pass `width` to size it explicitly. Degrades to `-`.

#### `check_row(state, name, summary="", *, name_w=13)`

One check row: two-space indent, the coloured `status_glyph(state)`, the check `name` in a fixed `name_w`-wide column, then a one-line `summary`. The fixed column keeps every summary aligned.

```
  ✓ system       en-GB
  ○ app-server   not running (ephemeral mode)
  ⚠ state        CODEX_HOME could not be resolved
```

#### `detail_row(key, value="", *, key_w=25)`

One key/value line nested under a check row: six-space indent, the `key` dim in a fixed `key_w`-wide column, then the `value`. Emit these in the detailed view; suppress them in a `--summary`-style compact view (check rows only).

```
      os                       Windows 11 [64-bit]
      search command readiness ripgrep 15.2.0
```

A key at or past `key_w` overflows with a single trailing space, so a long key never abuts its value.

#### `status_tally(counts, verdict=None)`

The count line that closes a report. `counts` maps state names to integers, rendered in canonical order (`ok idle notes warn fail`), joined by a dim ` · `, with a trailing coloured `verdict` word — green unless it names a failure, defaulting to `"failed"` when any `fail` count is non-zero else `"ok"`.

```
17 ok · 1 idle · 1 notes · 0 warn · 0 fail ok
```

The verdict rides this line, so a status command needs **no** top headline — see `layout-command-shapes.md` § *Status commands*.

#### `hint_footer(pairs, *, cols=2)`

A dim grid of `<flag>  <description>` mode hints, `cols` per row — the footer a top-level command prints to advertise its other output modes. `pairs` is a sequence of `(flag, description)` tuples. Suppress it in `--quiet` and `--json`.

```
--summary compact output       --all expand truncated lists
--json redacted report
```

## Which width to pass

Flowing **content** — wrapped name lists, prose, fitted paths — targets `content_width()` = `min(terminal, 92)`, not the raw terminal width. On a wide terminal a long line then **wraps to multiple lines** (with a hanging indent) or middle-truncates, instead of sprawling edge to edge where the eye loses the row. Override the `92` cap with `CONSOLE_MAX_WIDTH`; a narrower terminal still wins.

- **Flows → `content_width()`**: anything whose length varies run-to-run — `name_list()` inventories, `wrap()`ed prose, `fit_path()` paths. These all already route through it; new content should too.
- **Rules and tables → `content_width()`**: use the same cap as flowing content. Apply the whole-set fallback in `style.md` when table fields no longer fit.

Rule of thumb: if you're about to pass `term_width()` to a wrap/truncate budget, use `content_width()` instead. Reach for `term_width()` only when a line is meant to span the whole window.

## Vendoring and porting

Load before vendoring `console.py` into another project, checking a vendored copy for drift, or porting the console conventions to a shell, Makefile, or Node surface.

### Vendoring into another project

`console.py` is self-contained — pure stdlib, no relative imports. Drop the file into the consumer project's command-scripts directory and import directly:

```python
from console import (
    __version__,
    USE_COLOR, USE_VT, USE_ASCII,
    banner, section_banner,
    green, yellow, red, cyan, magenta, dim, bold, glyph, status_glyph,
    identity, category,
    report_title, rule, check_row, detail_row, status_tally, hint_footer,
    fmt_path, relto, fit_path, show_path,
    term_width, content_width, wrap, hang, bullet, name_list,
    mode_badge, elapsed_str, output_mode_from_args,
    cli_error, examples_epilog, next_hint, warn, pad,
    ProgressBar, progress_supported, line_reset,
)
```

This mirrors the public API enumerated in `references/module.md`; nothing documented there is omitted. `USE_COLOR` and `term_width` can also be referenced as module attributes (`console.USE_COLOR`, `console.term_width()`) when the consumer prefers not to bind them at import.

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
