# Colour and glyph vocabulary

The shared semantic vocabulary: which colour means what, the status glyphs and their ASCII fallback, and how paths render. Read before introducing any colour or glyph.

## Colour discipline


Colour carries meaning, not decoration. Pick by signal, not by aesthetics.

For `plain` and `bar`, [Plain visual contract](style.md) fixes the text roles across help and runtime pages: blue identities/commands, gray category labels and descriptions/evidence, and default-foreground headings. The table below owns semantic marker colors. Helper defaults below do not override those preset text roles. The bundled `identity()` (blue) and `category()` (gray) wrappers implement those label roles. For state-bearing table cells, [Table semantics](table-semantics.md) owns contextual green/yellow/cyan/red mappings and their precedence over generic blue/gray text.

| Wrapper   | Meaning |
| --------- | ------- |
| `green`   | success, "would do this", "this is what got created"; `[apply]` badge |
| `cyan`    | structure / navigation (`▸` subject pointer, `▌` phase bar, `→ next:` / `→ fix:`) **plus** the change glyph `~` — re-point / update / a pin drifted behind upstream (benign drift, which may still be *surfaced* in `needs attention`). A **broken / missing / conflicting** state is not benign — glyph it `x` or `!`, never `~`. |
| `yellow`  | skipped, deferred, deprecated, "needs your attention"; `[dry-run]` badge |
| `red`     | failure, conflict, broken, missing |
| `magenta` | no assigned role — available, but pick a deliberate convention before using |
| `dim`     | metadata / scaffolding text — labels, keys, paths, separators, detail rows |
| `bold`    | titles, group / region headings, final verdict; keep metrics normal weight |

`magenta` has no assigned role — group and section headings are bold Title Case with no colour. The wrapper stays in the palette; don't borrow it for content without a deliberate convention.

**Keep text roles stable across states.** Primary identities stay blue; supporting text stays readable gray. A semantic marker or state cell carries success, attention, or failure. Do not dim entire rows or switch an identifier's color because its state changed. Tables retain gray secondary identities even on problem rows. This separates identity from state without hiding the problem.

The historical cyan hint-prefix helpers remain in the API. Plain composition uses blue for the complete fix/next instruction; structural pointers and phase bars retain cyan. Follow the preset when adapting helpers for a new surface.

### Status glyphs — the health vocabulary

A **status or diagnostic** command (`doctor`, `status`, health check) keys each row with one of five *state* glyphs, distinct from the *diff* glyphs (`+ ~ = -`) an **action** command uses for change. `status_glyph(state)` renders the coloured glyph, degrading to a bracketed ASCII form that still carries the state in text:

| State    | Glyph | ASCII  | Colour   | Meaning |
| -------- | ----- | ------ | -------- | ------- |
| `ok`     | `✓`   | `[ok]` | `green`  | passing / healthy |
| `idle`   | `○`   | `[--]` | `dim`    | inactive / not running (a benign non-state) |
| `update` | `↑`   | `[up]` | `cyan`   | an update or notice is available (alias `notes`) |
| `warn`   | `⚠`   | `[!!]` | `yellow` | degraded — needs attention, not broken |
| `fail`   | `✗`   | `[XX]` | `red`    | failed / broken / missing |

Reach for the status vocabulary when the row reports a **state you checked**; reach for the diff vocabulary when it reports a **change you made**. Don't mix the two in one command — a `status` report is all `✓ ○ ↑ ⚠ ✗`, a `sync` is all `+ ~ = -`. (`✗` degrades to a bare `x` in a `cli_error` header but to `[XX]` as a status glyph — `status_glyph()` resolves the status form independently of `glyph()`.)

### Glyph vocabulary

Inside each section, one line per entry, opened with a single-character glyph. One glyph means one thing — reusing a glyph for a second meaning destroys scannability. There are **two glyph vocabularies**, and a command uses exactly one:

- **Diff glyphs** (`+ ~ = -`) — for an **action** command reporting *change* it made (a sync, install, build, format). Below.
- **Status glyphs** (`✓ ○ ↑ ⚠ ✗`) — for a **report / status / health** command keying each row by the *state* it checked. Rendered via `status_glyph()` / `check_row()`; see **Status commands** and `module.md` → *Status glyphs*.

Pick by the question the row answers — "what changed?" → diff; "what state is it in?" → status. Don't mix them in one command.

The diff vocabulary, with the ASCII form to fall back to (see **Glyph fallback** below):

| Glyph | ASCII | Wrapper | Meaning |
| ----- | ----- | ------- | ------- |
| `+` | `+` | `green` | created / installed / would-create |
| `~` | `~` | `cyan` | re-pointed / updated / diverged pin — benign drift, nothing broken |
| `=` | `=` | `dim` | already current / clean / unchanged |
| `-` | `-` | `yellow` | skipped / pruned / orphan (intentional, with reason) |
| `!` | `!` | `yellow` | warning — needs action (also via `warn()`) |
| `x` | `x` | `red` | failed / conflict / broken / missing |
| `▸` | `>` | `cyan` | subject pointer (col-2 head) |
| `▌` | `#` | `cyan` | phase bar (`bar` profile only) |
| `·` | `\|` | `dim` | pill / tally separator |
| `─` | `-` | `dim` | rule above a total, or a `rule()` zone separator |
| `→` | `->` | `cyan` | hint prefix (`→ next:` / `→ fix:` / `→ try:`) |
| `✗` | `x` | `red` | error-block header (`cli_error`) |

The status vocabulary (report commands) — `✓` ok (green), `○` idle (dim), `↑` update/notes (cyan), `⚠` warn (yellow), `✗` fail (red) — degrades to `[ok] [--] [up] [!!] [XX]` and is documented in full in `module.md`. (`✗` degrades to a bare `x` as a `cli_error` header but to `[XX]` as a status glyph; `status_glyph()` resolves the status form independently.)

Per-entry shape: `    <glyph> <name>  <context>` at col 4 (diff), or `check_row()`'s `  <glyph> <name>  <summary>` at col 2 (status).

**`~` is benign drift, not breakage.** Cyan is the structure/navigation colour (bars, subject pointers, hints) plus the change glyph `~` — a re-point, an update, or a pin that has drifted behind upstream. A `~` can legitimately sit inside `needs attention`: a diverged pin is *surfaced* so you re-vendor when ready, which is not the same as *broken*. Reserve `x` (or `!` for a softer warning) for a **broken, missing, or conflicting** state; never glyph breakage `~`. `magenta` is unassigned — don't borrow it for content without a deliberate convention.

### Glyph fallback

Each non-ASCII glyph above has an ASCII form (`▸`→`>`, `▌`→`#`, `·`→`|`, `─`→`-`, `→`→`->`, `✗`→`x`); the diff glyphs `+ ~ = - ! x` are already ASCII. The **status** glyphs degrade separately, through `status_glyph()`, to bracketed forms that keep the state legible in text (`✓`→`[ok]`, `○`→`[--]`, `↑`→`[up]`, `⚠`→`[!!]`, `✗`→`[XX]`). When stdout can't represent a glyph, substitute the ASCII form, preserve colour and column alignment, and never raise `UnicodeEncodeError`.

`console.py` implements this. At import it sets `USE_ASCII` — `True` when `CONSOLE_ASCII` is set or stdout's encoding can't encode the glyph vocabulary — and `glyph(ch)` returns the ASCII fallback when `USE_ASCII`, the glyph unchanged otherwise (`status_glyph()` does the same for the status set). The module already routes its own glyphs through it (`section_banner`, `check_row`, `rule`, `cli_error`, `next_hint`, `fit_path`, `ProgressBar`). **Any glyph a command emits directly** — `▸`, `▌`, `·`, `─` in your own f-strings — should be wrapped the same way: `cyan(glyph("▸"))`, not a bare `cyan("▸")`. `USE_ASCII` and `USE_COLOR` are independent axes; under the brain dispatcher (which reconfigures stdout to UTF-8 before import) `USE_ASCII` is `False` and glyphs render unicode.

**Adding a glyph means editing two tables.** The probe reads one string, `_GLYPH_VOCABULARY`, and the fallback reads `_GLYPH_ASCII` — so a glyph added to the map but not the probe is one whose fallback may never fire, on an encoding that happens to accept every other character in the set. A `test_console_glyph_fallback.py` pins the pairing in both directions.

**The fallback protects the module's glyphs, not the caller's prose.** Nothing routes an em dash in a verdict or a curly quote in a hint through `glyph()`, so when the probe fails the module also reconfigures stdout and stderr with `errors="replace"` — a narrow stream then loses a character instead of raising `UnicodeEncodeError` partway through a report. Do not read that as licence to skip `glyph()`: a replaced character is a visible defect, and the ASCII form is the readable answer. Glyphs are decorative for screen readers regardless: always pair a glyph with a text word (`x bug-detective (missing)`), never rely on the glyph alone.

### Restyling captured subprocess output

A front door that captures a child command's stdout and frames it must re-apply the styling the capture stripped: the child wrote to a pipe, so its `USE_COLOR` was `False` and every wrapper was an identity function. Two rules keep that restyler honest:

- **Match both glyph forms.** The child resolved `USE_ASCII` against a pipe; this process resolves it against the terminal. The two need not agree, so a restyler's marker table lists the unicode glyph *and* its ASCII fallback for every marker it recognizes (`▸`/`>`, `·`/`|`, `⚠`/`[!!]`, `✗`/`[XX]`). Matching only the form this process would emit silently no-ops on a child that degraded.
- **Key on the row's leading token, not on substring presence.** Split the captured line into indent, first token, and remainder, then dispatch on that token. A `glyph in line` test can't distinguish a row's own marker from the same character inside its text, and it can't express whole-row styling — it only ever wraps the marker.

Prefer emitting the same styling from the child as well, so a direct run of the child in a terminal reads identically. The restyler reproduces the child's intent; it does not own it.

## Path rendering


`fmt_path(p)` picks the shortest readable form:

- cwd-relative if `p` is under cwd,
- `~/...` if under `$HOME`,
- absolute otherwise.

Always forward slashes (Windows-friendly). Use it for paths in headers and per-entry lines.

`relto(p, base)` forces `p` relative to `base`; falls back to `fmt_path` when `p` is not under `base`. Use when displaying a path next to a known anchor (e.g. project name in a workspace listing).
