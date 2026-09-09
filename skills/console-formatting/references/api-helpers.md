# `console` API — helpers and report rows

Width, wrapping, hanging indents, bullets, name lists, and the status/diagnostic row builders. Read when composing output rather than emitting single lines.

## Higher-level helpers


These encode small output conventions on top of the primitives. Stateless, no third-party deps — drop them into any CLI that wants the same look.

### `term_width(default=100)`

Returns terminal columns via `shutil.get_terminal_size((default, 24)).columns`, falling back to `default` on `OSError`. Use for **full-width** layout — section rules, tables that span the terminal. For flowing *content*, use `content_width()` instead.

### `content_width()` — the wrap standard

`min(term_width(), 92)`. The single wrap/fit target for **flowing content**: wrapped lists, prose, fitted paths. Caps lines so they wrap to multiple lines (or truncate) on a wide terminal rather than sprawling to the full width. Override the `92` cap with the `CONSOLE_MAX_WIDTH` env var (the prefix is `ENV_PREFIX`, neutral by default so the module vendors cleanly); a narrower terminal still wins. Rule of thumb: if a line *flows* (could be longer or shorter run-to-run), size it with `content_width()`; if it *spans* (a rule or table sized to the window), use `term_width()`.

### `wrap(text, *, indent="", subsequent_indent=None, width=None)`

Fill prose to `content_width()`, returning a joined multi-line string with a hanging indent (`subsequent_indent` defaults to `indent`). Long unbreakable tokens (paths, slugs) are never split. The standard way to wrap prose — use it instead of bare `textwrap.fill` + `term_width()` so every command wraps at the same width.

### `hang(head, tail, *, head_w=None, width=None)`

Render a fixed `head` immediately followed by `tail`, wrapping `tail` to `content_width()` with a hanging indent aligned under where `tail` begins — so a long tail (and any path it carries) never exceeds the cap. Pass `head_w` (the head's *visible* width) when `head` carries ANSI colour, since its byte length would overcount the indent. `tail` must be plain text; colour the head, not the wrapped body. The primitive for a `<fixed-label> <flowing-tail>` line (e.g. an audit `pair  NN%  tokens…` row).

### `bullet(marker, text, *, indent=4, width=None)`

Render a `<indent-spaces><marker> <text>` finding line, wrapping `text` to `content_width()` with a hanging indent aligned under the message (not the glyph). `marker` is the already-coloured one-column glyph (`green('+')`, a severity glyph); `text` is the plain message. The canonical shape for a linter/audit finding — every finding line in the brain's linters routes through it so long `message: path` diagnostics wrap uniformly instead of sprawling.

### `name_list(label, names, *, indent="  ", label_w=None, sep=" · ", label_color=bold, name_color=None)`

Print `label` then `names` joined by `sep`, wrapped to `content_width()` with a hanging indent aligned under the first name. Wraps on plain length and colours after, so ANSI never skews the column. `label_w` right-pads the label so sibling calls align their name columns; `name_color` is a `str→str` colour fn applied to every name. The canonical renderer for a labelled, comma/dot-joined inventory line.

### `fit_path(path_str, reserve=30)`

Middle-truncate a path so a body line still fits. `reserve` is how many columns to keep free for trailing context to the right of the path. Filename is always preserved; the head segment and parent dir are kept when budget allows. Cap at `max(24, content_width() - reserve)` — so path-bearing lines respect the same width standard as wrapped text.

```
inbox/some-very-long-multi-word-filename-that-overflows-the-line.md
        ↓
inbox/…/multi-word-filename-that-overflows-the-line.md
```

### `show_path(p, reserve=30)`

Convenience: `fit_path(fmt_path(p), reserve=reserve)`. Use this anywhere a `Path` appears in a body line.

### `mode_badge(dry_run)`

Returns the canonical `[dry-run]` (bold yellow) or `[apply]` (bold green) badge. Place at the start of the `done` line so the user can see "am I about to write?" without reading every word. Pairs with `elapsed_str()` on the same line.

```python
print(banner("done"))
print(f"  {mode_badge(args.dry_run)}  {dim('elapsed:')} {elapsed_str(time.monotonic() - t_start)}")
```

### `elapsed_str(seconds)`

Compact wall-time formatting. Sub-second runs render in ms (`420ms`); seconds with one decimal up to a minute (`3.2s`); minutes-and-seconds beyond (`1m12s`). Always short enough to share a line with `mode_badge()`.

Measure with `t_start = time.monotonic()` at the top of `main()` and `time.monotonic() - t_start` at the `done` line.

### `output_mode_from_args(args)`

Resolves the argparse Namespace into a single mode label: `"json"`, `"quiet"`, `"verbose"`, or `"default"`. Precedence is `json > quiet > verbose > default` so the most restrictive mode wins when flags collide. Use this so each command can branch off one label instead of the full flag matrix.

```python
mode = output_mode_from_args(args)
if mode == "json":
    print(json.dumps(envelope, indent=2)); return
show_context = mode not in ("quiet", "json")
show_summary = mode != "quiet"
```

See `layout-command-shapes.md` § *Output modes* for the three-mode discipline (which regions appear / disappear at each level).

### `cli_error(action, reason, hint=None)`

Writes a canonical action-oriented error block to stderr. Use instead of bare `stderr.write("foo: bar\n")` — the structured form is scannable and points the reader at a fix.

```
✗ build failed
  reason  config.yml has no `targets:` block
  → try:  add at least one target under targets:, or pass --config=other.yml
```

Always include a `hint` when there's a sensible command the user can paste. Omit when there genuinely isn't one.

### `examples_epilog(*lines)`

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

### `next_hint(text)`

Print `→ next: <text>` (cyan glyph + dim body) on its own line, preceded by a blank line. Use after a successful run to point the reader at the likely next command.

```
→ next: mytool verify --strict
```

A multi-command dispatcher can wire this automatically (using a per-command `next:` field in its command registry); standalone scripts call it directly at the end of `main()`. Suppress when the run is producing machine-readable output (`--json`, `--quiet`) so the hint doesn't corrupt parseable streams.

## Status / diagnostic report layout


Six helpers render the `codex doctor` report grid — a title line, glyph-keyed check rows over indented detail, a full-width rule, and a count tally. Use them for a **read-only status / health / diagnostic** command; an action command that reports change uses `banner()` regions + diff glyphs instead. `layout.md` → *Status commands* covers when to reach for this shape and how the rows order on a problem run.

### `report_title(name, version=None, platform_str=None)`

The first line of a report: `<Name> v<version> · <platform>`, name and version bold, ` · ` separators dim. Print it, then a blank line, then the first group.

```
Brain Doctor v0.5.0 · windows-x86_64
```

### `rule(width=None, char="─")`

A full-width horizontal rule — the separator between the report's major zones (a notices callout, the body, the tally footer). Spans `content_width()` by default; pass `width` to size it explicitly. Degrades to `-`.

### `check_row(state, name, summary="", *, name_w=13)`

One check row: two-space indent, the coloured `status_glyph(state)`, the check `name` in a fixed `name_w`-wide column, then a one-line `summary`. The fixed column keeps every summary aligned.

```
  ✓ system       en-GB
  ○ app-server   not running (ephemeral mode)
  ⚠ state        CODEX_HOME could not be resolved
```

### `detail_row(key, value="", *, key_w=25)`

One key/value line nested under a check row: six-space indent, the `key` dim in a fixed `key_w`-wide column, then the `value`. Emit these in the detailed view; suppress them in a `--summary`-style compact view (check rows only).

```
      os                       Windows 11 [64-bit]
      search command readiness ripgrep 15.2.0
```

A key at or past `key_w` overflows with a single trailing space, so a long key never abuts its value.

### `status_tally(counts, verdict=None)`

The count line that closes a report. `counts` maps state names to integers, rendered in canonical order (`ok idle notes warn fail`), joined by a dim ` · `, with a trailing coloured `verdict` word — green unless it names a failure, defaulting to `"failed"` when any `fail` count is non-zero else `"ok"`.

```
17 ok · 1 idle · 1 notes · 0 warn · 0 fail ok
```

The verdict rides this line, so a status command needs **no** top headline — see `layout-command-shapes.md` § *Status commands*.

### `hint_footer(pairs, *, cols=2)`

A dim grid of `<flag>  <description>` mode hints, `cols` per row — the footer a top-level command prints to advertise its other output modes. `pairs` is a sequence of `(flag, description)` tuples. Suppress it in `--quiet` and `--json`.

```
--summary compact output       --all expand truncated lists
--json redacted report
```
