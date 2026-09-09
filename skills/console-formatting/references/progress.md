# Progress — single-line bar for long batch operations

A live progress bar for commands that iterate over a non-trivial number of items (batch converters, syncers, bulk validators, fetch loops). Single line, redraws in place via ANSI escapes; degrades to no-op in non-TTY contexts.

## When to use

Add a bar when **all three** hold:

- The command processes more than a handful of items (rule of thumb: ≥ 5, or a per-item cost the user can perceive).
- The work is sequential and visible from the calling process — not a fan-out where status comes from elsewhere.
- The default output mode hides per-item detail (deferred to `--verbose`). The bar is what replaces those scrolling lines.

Skip the bar when:

- The command runs in well under a second total. The bar would flash and disappear.
- The user is expected to pipe / capture output (the canonical non-TTY case — `progress_supported()` is already False, so this happens automatically; the note is to call out that you should *design* for it too: include enough status in regular regions so a piped run is still informative).
- Per-item lines are already the default surface (`--verbose` style) — adding a bar on top creates churn.

## API

Two pieces from `console`:

```python
from console import ProgressBar, progress_supported
```

- `progress_supported() -> bool` — wraps the same conditions as `USE_COLOR` (TTY + ANSI). Branch on it before instantiating.
- `line_reset(stream=None) -> str` — `"\r\x1b[2K"` on a terminal, `""` otherwise. The prefix any writer that is *not* holding the bar applies to each row it starts; see *Interleaving with other writers* below.
- `ProgressBar(total: int, width: int = 28)` — one bar instance per loop. State: `done` (int counter), `total`, `width`.
  - `.draw(label="")` — erase current line and re-render at the current count.
  - `.tick(label="")` — increment `done`, then `.draw()`.
  - `.clear()` — erase the bar's line (no redraw). Call once before each interleaved error line, and once at the end of the loop.

The rendered shape:

```
  [██████░░░░░░░░░░░░░░░░░░░░] 6/28  21%   current-file.pdf
```

`cyan` for the bar rule, `bold` for the counter, `dim` for the percentage and label. Labels longer than 48 chars are truncated with a leading ellipsis.

## Caller pattern

The canonical loop interleaves per-item error lines (which scroll) with the bar (which redraws on the line below):

```python
bar = ProgressBar(len(to_do)) if progress_supported() and not args.verbose else None

if bar:
    bar.draw("starting…")

for item in to_do:
    if bar:
        bar.draw(item.name)
    try:
        do_work(item)
        if args.verbose:
            print(f"    {green('+')} {item.name}  …")   # per-item line in --verbose
        ok += 1
    except Exception as e:
        if bar:
            bar.clear()
        print(f"    {red('x')} {item.name}  {dim(str(e))}")   # always show failures
        failed.append(...)
    if bar:
        bar.tick(item.name)

if bar:
    bar.clear()
```

Key invariants:

- The bar is mutually exclusive with the default per-item line stream. If your command has `--verbose`, the bar runs when `verbose` is False; in `--verbose` you get the scrolling per-item lines and no bar.
- Failures **always** print a line — even in non-verbose mode. `bar.clear()` first, print the failure, then the next iteration redraws the bar. Errors must be visible.
- `bar.tick()` advances even on failure so the counter reflects items *processed*, not items *succeeded*. The SUMMARY region carries the success/failure split.
- After the loop, `bar.clear()` removes the bar before SUMMARY/TOTAL prints. Skip this and the bar's last frame stays in the scrollback above SUMMARY.

## Interleaving with other writers

`clear()` is a protocol between the bar and the one caller holding it. It covers nothing else, because a frame is left **standing** on the line between redraws: `draw()` returns to column 0, renders, and stops with the cursor at the frame's end. Any writer that then starts a line appends to it.

That second writer is common as soon as a command grows past one loop — a `logging` handler on `stderr`, a watchdog thread reporting a stall, a parent process multiplexing several jobs onto one console. None of them can call `clear()`; the last cannot even see the bar, which lives in a child process. The result:

```
files  ████████░░░░  73%  eta 0:04Done: 12 of 30 converted
```

**Every writer that starts a logical line prefixes `line_reset(its_stream)`.** `\r` returns to column 0, `\x1b[2K` erases the line, and the row lands clean whatever was standing and whoever drew it. The bar's next `draw()` then re-renders on the fresh line below, so the reader keeps both.

Three rules make this hold:

- **Gate on `isatty`, never on `NO_COLOR`.** `NO_COLOR` asks for no colour; it does not ask for an unmanaged cursor, and folding the two would hand anyone who sets it the appended-row defect back. The asymmetry with `progress_supported()` is deliberate: `NO_COLOR` turns *this module's* bar off, and leaves the reset on, because the frame standing on the line may have been drawn by a writer that never consulted this module — another library's bar, or a child process.
- **Ask each stream, not the module.** `line_reset` evaluates `isatty` and VT support on the stream it is given, because the writer that must clear the line is usually not the one that drew on it: a logging handler holds `stderr` while the bar draws on `stdout`, and `cmd > run.log` leaves one a terminal and the other a file. The module-level `USE_VT` answers for `sys.stdout` alone.
- **Prefix unconditionally where a writer only ever emits whole, newline-terminated rows** (a logging handler, a status notice). On a clean line the escape is a visual no-op, so a flag tracking whether a frame stands is state you do not need.
- **Gate it where a writer also emits partial lines.** A stream wrapper that receives text in fragments leaves the cursor mid-line on its own account; erasing there destroys the row it is halfway through writing. Track whether the *last* write was a redraw frame, and reset only then.

Cursor state is what makes this work across processes, and a shared flag is what does not. When the bar and the interrupting row come from different processes, neither can read the other's variables — but both write to the same terminal, so an unconditional erase from either one lands correctly.

A writer whose text also reaches a log file emits the escape on the **console copy only**. A tee that paints one string into both sinks puts ANSI into the file, where it is corruption rather than styling.

## Relationship to --verbose

The bar is the default-mode visual; per-item lines are the verbose-mode visual. They serve the same purpose — telling the user "things are happening" — at different densities. Pick one based on mode:

| Mode      | Bar  | Per-item lines                |
| --------- | ---- | ----------------------------- |
| default   | yes  | failures only                 |
| verbose   | no   | every item, glyph at col 4    |
| quiet     | no   | failures only                 |

In `--quiet` and `--json` modes the bar should also be off — quiet readers don't want screen churn, and JSON consumers can't parse ANSI.

## Non-TTY behaviour

`progress_supported()` returns False when:

- `stdout.isatty()` is False (output piped to a file or another command).
- `NO_COLOR=1` is set.
- The Windows console can't enable VT mode.

In those cases the caller skips instantiating a bar entirely. The command should still print enough context in the regular regions (DESCRIPTION, PARAMETERS, CONVERT count, SUMMARY) that a captured log is informative without per-item streaming. If per-item logging matters for a non-TTY run, the user is expected to add `--verbose` explicitly.

## Tuning the width

`width=28` is the default and works in 80-col terminals with room left for the counter, percentage, and a moderate filename. If the labels are noticeably longer (long paths, multi-word descriptions) and the bar pinches the rendering, drop the width or use `fit_path()` on the label before passing it in. Anything narrower than ~16 is too coarse — single-character jumps become large percentage moves.
