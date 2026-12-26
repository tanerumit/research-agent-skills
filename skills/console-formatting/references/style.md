# Style

The one authority for how output looks: which preset a command tree uses, and the fixed tokens of the Plain visual contract (typography, hierarchy and indentation, spacing, width and wrapping, tables, colour roles, and nested tests). `bar` inherits everything and changes only the phase boundary. Read this before writing a layout contract. `colour-and-glyphs.md` owns glyphs and their fallbacks; `table-semantics.md` owns table column roles.

## Presets

Choose once per command tree, not once per command. A preset fixes presentation; the command archetype still determines which facts and regions are useful.

### Selection and inheritance

1. Inspect the project's shared formatter and documented output convention. Reuse its accepted preset. An established custom style remains a migration input; do not silently replace it or infer acceptance from one command.
2. For a new tree use `plain`. Use `bar` when the owner prefers stronger phase boundaries. Both presets apply to action, status, and dispatcher commands; neither selects verbosity or the number of regions.
3. Record the name once in the existing CLI convention or shared formatter, together with any justified project-wide overrides. Reference that choice from command layout contracts. Do not add a config file or runtime flag just to store a design choice.
4. Put composition in the project's shared presentation layer. Commands supply facts and semantic roles; they must not independently choose heading styles, blank lines, alignment widths, or marker colors. A vendored `console.py` provides primitives, not automatic enforcement of a preset.

### Stable choices and ownership

The accepted Plain palette is fixed: blue primary identities/commands, gray supporting text, neutral bold headings, and semantic state colors. For tables, load [Table semantics](table-semantics.md): only the primary identity column is blue; supporting identifiers are gray. These choices apply across help, reports, actions, pipelines, and test results, not just the example that introduced them.

Resolve presentation in this order:

1. Preserve facts, explicit state, accessibility, and machine-output contracts.
2. Apply the preset's semantic role and table-column rules.
3. Apply its fixed typography, spacing, width, wrapping, and palette tokens.
4. Adapt content to the command's archetype and supported verbosity modes.

An API helper's historical appearance or an older code example does not override the preset. API references document current behavior; consumers must compose or adapt helpers where they differ. A preview accent selector is a comparison aid, not a runtime option or permission to vary colors between pages.

Keep one role-to-style map and one column schema per table family in the shared formatter. Assign roles before formatting; measure unstyled text, choose one layout for sibling rows, wrap, then apply styles. Preserve roles on continuation lines and in stacked records. Do not style rendered strings by searching for words such as `clean`, `failed`, or `branch`.

Use the visual contract's identity/category/detail text roles for row labels at every level. Fixed category names such as `roles` and `skills` are supporting labels, not primary identities; both `plain` and `bar` render them gray. Changing the shared runtime role map updates its consumers; changing this document alone does not update command implementations. For an existing tree, inventory hard-coded styling, migrate callers to semantic roles, and verify representative sibling commands before claiming tree-wide adoption.

Record intentional deviations once beside the tree's preset selection, with their reason and affected roles. New commands inherit that decision. Revisit the shared decision when it changes; do not accumulate per-command exceptions.

### Content stays consistent across commands

- Action rows use the diff vocabulary; checked-state rows use the status vocabulary. Choose by command purpose, not by preset. Completion receipts may use a success checkmark; that is not an item diff row.
- Completed problem reports lead with `Needs Attention` and an actionable fix. Streaming commands show problems as discovered; do not pretend to reorder already emitted output. Keep the same hierarchy in both cases.
- Default action output shows changes; verbose adds unchanged items and evidence at the same indent levels. Quiet suppresses success chatter while retaining requested data and essential diagnostics. JSON bypasses all presentation and preserves command facts. See `layout-command-shapes.md` for mode compatibility when migrating existing commands.
- Status output keeps the verdict in its closing tally. An action can use a headline or closing receipt, but must select one verdict home consistently.

### Plain reference template

Use `plain` as the reference style. Copy the semantic structure, replacing sample subjects and counts with computed facts. Omit the title for routine short commands; add phase rules only for an actual multi-phase run. These are fabricated layouts, not runnable command examples or captured output.

Action, default mode; this entire block is the requested human-readable report:

```text
Changes
  + rainfall inputs  3 files created
  ~ model settings   parameters updated

Done
  Complete · 2 items changed
```

The unit is changed items, not files: one item represents three files. A no-op reduces to `Up to date`. In quiet mode both successful action receipts disappear unless the command's primary result is data the caller requested.

Status report; the verdict belongs only in the tally:

```text
Checks
  ✓ configuration  loaded
  ✓ inputs         available

────────────────────────────────────────
2 ok · 0 warn · 0 fail · Healthy
```

Execution failure, on stderr, with a nonzero exit status:

```text
✗ Could not build catchment model
  reason  models/catchment/input.yml is missing
  → fix: restore the input file and rerun
```

For multi-phase output, wrap each meaningful phase with the `plain` rule/title pair, then reuse these regions. Emit one overall receipt. Only add `Settings` when inputs or run mode materially explain the result. The examples abbreviate rules to 40 columns for readability; render them at the actual content width.

## Plain visual contract

These are fixed tokens, not a menu for each command. `bar` changes only the phase rule/title pair to cyan `▌`, one space, bold UPPERCASE; every other token is inherited from `plain`. Use semantic role names below when mapping output, rather than assigning ambiguous Markdown heading levels.

### Typography

- Terminal: the user's monospace face, size, and line height. Recommend Cascadia Mono, 12 pt, normal base weight for Windows Terminal; Consolas is the fallback. Never change terminal settings from a command. Font selection belongs to the [terminal profile](bibliography.md#^windows-terminal-appearance).
- HTML terminal preview: `"Cascadia Mono", Consolas, monospace`, 14 px, line-height 1.5, weight 400; strong text uses 700. Disable ligatures and use tabular numerals. All output levels use the same font size. Browser controls may use a sans-serif face; terminal content may not.
- Emphasis: bold only titles, phase/region headings, subsection labels, and the final verdict. Body, subject names, numbers, paths, and test names are normal weight. No italic, underline, inverse video, backgrounds, or emoji decoration.
- Case: Title Case for fixed title/phase/region labels; lowercase with a colon for subsection labels and evidence keys. Preserve identifiers and user values.

### Hierarchy and indentation

Columns are zero-based positions of the marker, or first character when there is no marker. Indent with ASCII spaces, never tabs. Indentation is semantic; wrapping must not make a child resemble a sibling.

| Role | Column | Typography | Prefix / shape |
| --- | ---: | --- | --- |
| Run title | 0 | bold | `Tool Command`; once per multi-phase run or named report |
| Subtitle | 2 | dim | optional context, no label or marker |
| Phase | 0 | bold | dim rule above; `Phase Name` |
| Region | 0 | bold | `Region Name`; no rule, marker, or colon |
| Subsection | 2 | bold | `inputs:`; children at 4 |
| Subject / group | 2 | normal | structural `▸` or state marker, then one space |
| Operation / item | 4 | normal | state/change marker, then one space |
| Nested check / sub-item | 6 | normal | same vocabulary as parent items |
| Evidence | parent + 2 | gray, normal weight | `key  value`; maximum column 8 |
| Status evidence exception | 6 | gray, normal weight | below a col-2 check row |
| Body paragraph | 2 | normal | no marker; child prose uses parent + 2 |
| Fix / next hint | owner + 2 | blue, normal weight | `→ fix:` or `→ next:`; cap at 8 |
| Action receipt | 2 | bold verdict, normal metrics | below `Done` |
| Status tally | 0 | bold verdict, normal metrics | dim rule above; no `Done` |

Top-level result items may occupy the subject slot without a containing subject. Do not add empty nesting levels merely to reach column 4. At maximum depth, flatten further ancestry into a `parent / child` label; do not invent a deeper indent or a new glyph. Continuations align with their field's first character, not its marker; this hanging indent is not an additional semantic level.

### Vertical rhythm

| Boundary | Empty lines |
| --- | ---: |
| Before the first output line / after the last output line (run frame) | 1 |
| Title → subtitle | 0 |
| Title block → first phase or region | 1 |
| Previous content → phase rule → phase title | 1 before rule; 0 rule-to-title |
| Phase title → first region | 1 |
| Between regions or sibling subsections | 1 |
| Region/subsection → first row | 0 |
| Subject/item → child/evidence | 0 |
| Between sibling rows, including wrapped rows | 0 |
| Body → `Done` or status tally rule | 1 |
| Tally rule → tally | 0 |

Coalesce adjacent requested gaps to one empty line. Never print two consecutive empty lines. The run frame sets every human-readable run off from the prompt, including one-line results; JSON, quiet, and passthrough of an interactive child process stay unframed. The tree's dispatcher owns the frame once, so commands emit no edge blanks of their own. Omit empty regions. Trivial results and action no-ops remain one line, without a title, subtitle, rule, or receipt heading.

### Page width and wrapping

Compute `W = min(terminal_columns, 92)` once per static render. The existing `CONSOLE_MAX_WIDTH` override replaces 92 for the whole tree; it must not become a different default per command. Without terminal geometry use the module's 100-column fallback, giving W=92 by default. Reject nonpositive override values in the consumer rather than passing them to layout calculations.

W includes indentation, markers, inter-column spaces, and content. It applies to titles, body, tables, rules, and receipts alike; do not mix terminal-wide rules with capped prose. A phase/tally rule is exactly W `─` cells (`-` in ASCII); an indented table separator is W minus its indent. No outer boxes, right border, centered text, horizontal padding to fill the page, or trailing spaces. Alignment padding exists only between fields. Left margin is column 0.

| Content | Continuation alignment | Overflow policy |
| --- | --- | --- |
| Title / heading | first heading character | wrap at words; repeat no rule or marker |
| Subtitle / paragraph | first text character | wrap at words |
| Marked row | first character after marker + one space | preserve the marker only on line one |
| Key/value evidence | first value character | preserve key only on line one |
| Fix command | first command character | visual wrap; no inserted shell continuation syntax |
| Receipt | first receipt character | wrap at field separator, then words |

If a prefix leaves fewer than 12 cells for a value, put the value on the next line at its owning row's child indent instead of producing a tall sliver. Never truncate a required identity, error, count, or command. Preserve long tokens even when they need a hard visual break; JSON and copied raw values keep the original token. Avoid depending on a wrapped shell command copied from a terminal; the preview's copy action should preserve its underlying command. For W below 20, use a linear unstyled label/value listing, suppress rules and column alignment, and preserve ancestry as breadcrumbs. Do not claim the full hierarchy fits. Narrow views at or above 20 retain the normal semantic indents.

### Columns and tables

Use borderless tables only for comparable records with at least two useful fields. Table starts at column 2 beneath its region; headers are bold, fixed Title Case; one dim separator follows the header, with no vertical borders or alternating backgrounds. Omit a header for ordinary check rows.

Read [Table semantics](table-semantics.md) for column roles, state colors, legends, and flexible-cell wrapping. State colors override generic blue/gray cell styling; green availability and yellow attention must survive the stacked layout. Within tables, blue is reserved for the first column's primary identity; supporting identifiers such as branches are gray, including in stacked records.

Compute one column layout for the entire sibling set. Full layout fits all fields; compact layout removes fields designated optional in the shared command schema, in their declared priority order. Keep two-cell field gaps in both. If essential columns still exceed W, stack the entire set: marker/name, then indented key/value rows. Do not switch individual siblings independently. Choose breakpoints from actual field budgets, not a hard-coded 80-column test. Identity, state, required metrics, and fix instructions are always essential. Row order follows the command's semantic order and stays fixed across widths.

Empty sets say `No <items> found` without an empty table. Missing values use `n/a`, pending values use `pending`, and zero is printed as `0`. A default truncated inventory ends with an explicit hidden-item count and a supported way to retrieve the rest; JSON always returns the complete requested data.

Keep identifiers and paths verbatim; casing applies to fixed heading labels. Use two spaces between row fields. Compute field widths once for sibling rows from visible text, after ASCII substitution and before color. Wrap continuations under their field; if essential fields cannot fit, stack them under the owning row. Never align each row independently or count ANSI bytes as columns.

Left-align names, descriptions, paths, and state labels; right-align numeric columns and elapsed values. Keep number and unit together. Use `elapsed_str()` for durations and plain decimal counts. Join receipt fields with ` · ` (` | ` in ASCII). Include version/platform only when diagnostic context needs them; timing belongs on the row whose work it measures. Do not right-justify metadata against the window edge. Essential identities and fix commands wrap without ellipsis; shortening a nonessential path requires an accessible full value.

Wrap paragraphs at word boundaries. Break an overlong token only as a last resort, preserving every character. For non-ASCII identifiers use terminal-cell width, including combining and wide characters, rather than string length. Resize and ASCII fallback may change alignment and wrapping, not facts or order.

Apply the same color roles on every help, action, status, pipeline, and test page:

- Blue: command syntax, subject/item/test identifiers, and fix/next instructions.
- Gray: category/operation labels, descriptions, trailing summaries, subtitles, evidence, metadata, and rules.
- Default foreground: bold headings/verdicts, totals, and essential standalone prose.
- Semantic markers retain green for success/creation, cyan for updates, yellow for attention, and red for failure. Structural pointers and the optional phase bar retain cyan. Identity names next to those markers remain blue, including failed items.

Apply these roles after wrapping as well as before it; continuation lines retain their role. Gray must remain legible, never low-opacity or hidden text. Do not dim an entire failed row or recolor its marker blue. With color disabled retain text, spacing, glyph meanings, and heading emphasis. `colour-and-glyphs.md` owns glyphs and fallbacks. Use `cyan(glyph("▌"))` for the bar; its ASCII fallback is `#`.

The palette is one command-tree decision, never a per-page option. Preview accent controls compare alternatives; they do not authorize command-specific overrides.

Assign a text role independently of its indentation and state. An **identity** names an actual project, artifact, dataset, or test and stays blue at any depth. A **category** names a fixed concern or operation (`roles`, `skills`, `hooks`, `configuration`, `clean`, `lint`) and stays gray, including on warning/failure rows. A **detail** supplies a count, description, or evidence and stays gray. Headings and state markers retain their separate roles. For example, beneath `Agent-system`, a project identity is blue while its `roles`/`skills` category labels and `11/11 linked` details are gray; each checkmark remains green. Do not treat every marked label as an identity or derive its color from depth.

Implement these roles once in the command tree's shared formatter. Commands pass facts and role names; the formatter owns their styles. A runtime role-map change then reaches those commands on their next run. Reference prose and HTML preview changes do not rewrite existing callers; migrate hard-coded styles and refresh pinned copies explicitly. Keep this role map consistent with the table-column roles in `table-semantics.md`.

`console.py` implements the two label roles as `identity()` (ANSI bright blue, 94) and `category()` (gray, `dim`), both behind the same color-capability gate. Call them from the shared formatter rather than hard-coding the codes in commands.

Use the terminal's semantic ANSI palette rather than imposing RGB colors. In the HTML reference, use foreground `#eaf0f2` on `#0c151d`, gray `#adb3bd`, blue `#82b4ff`, green `#92d5aa`, cyan `#78d6df`, yellow `#f1c779`, and red `#ff9d9d`. These are preview tokens, not an instruction to override users' light/dark terminal themes.

### Nested test results

Map test hierarchy onto the same roles; do not create a test-specific style. Run → title; test level (unit/integration/system) → phase; suite → region; group/module → subject; test → operation; assertion/parameter case → nested check; observed/expected values → evidence. Omit unused containers. Emit rows for failed tests in default mode, all selected tests in verbose mode. A state marker on a parent summarizes its children; tally terminal test cases once, never add ancestor roll-ups or diagnostic assertions to the test total.

```text
Project Tests
  local profile

────────────────────────────────────────
Unit Tests

Hydrology
  ▸ water_balance
    ✗ closes_budget
      ✗ residual_within_tolerance
        expected  <= 0.001 mm
        observed  0.004 mm
    ✓ rejects_negative_area

────────────────────────────────────────
1 passed · 1 failed · Failed
```

This is a hierarchy excerpt; a completed problem report still opens its body with `Needs Attention`. In a streaming run show failures when discovered.

## Relationship to established CLI practice

This preset is a house style, not an industry standard. Title Case, the 92-column cap, exact indentation, diff markers, and `Done` are deliberate local choices. The following behavioral conventions make it interoperable:

- Keep requested results on stdout; diagnostics and progress belong on stderr. An intentionally requested diagnostic report is itself a result, even when it contains failed checks. Usage failures go to stderr with a nonzero exit.
- Offer useful recovery advice; show next-step hints only when they help. Suppress nonessential messages in quiet mode. These choices follow [Command Line Interface Guidelines](bibliography.md#^clig).
- Keep human display and machine output distinct, as demonstrated by [GitHub CLI's formatting interface](bibliography.md#^github-cli-formatting). Preserve JSON field values across widths and presets; presentation must not truncate data or decorate the machine envelope.
- Honor a nonempty `NO_COLOR` regardless of its value. It requests removal of color, not necessarily bold or other attributes; ASCII is a separate option. See the [NO_COLOR convention](bibliography.md#^no-color).
- Decide terminal capabilities per destination stream. In redirected output, remove control codes and live redraws; retain useful static messages. Treat `TERM=dumb` as incapable of styling/cursor control. Rich illustrates this [terminal-aware degradation](bibliography.md#^rich-console).

Avoid using faint styling for essential facts; terminal themes control the actual contrast. Inspect light and dark themes, and verify understandable text without glyphs or color. An HTML demonstration does not establish screen-reader accessibility or terminal compatibility.

These are adoption requirements, not claims about every existing formatter. The bundled primitives do not implement a complete stream-aware renderer: their global color flag is based on stdout, and capability detection does not currently account for `TERM=dumb`. Their basic wrapping/padding helpers also do not enforce every long-token or terminal-cell-width rule. Check the consumer before claiming parity; do not silently weaken the preset to match a helper.

## Compare a family, not one attractive example

Preview the same preset on help, a table, an action, a status report, and a multi-phase command when improving a shared style. Exercise clean/no-op, changed, problem, and long identifiers at 50, 80, and 120 columns, with no color and ASCII independently. Check adjacent commands as well as the edited one for accidental divergence.

Use the shared formatter's fixture outputs as regression references once it implements this preset. Assert semantic offsets, blank-line boundaries, maximum cell width, whole-set table fallback, and unchanged data in machine mode. Include wide/combining Unicode characters and both sides of each computed breakpoint. Any changed token or exception is a tree-wide preset revision, not a local tweak. For tables, check primary versus secondary identity colors and each declared state mapping in both aligned and stacked views. Include a non-worktree example (such as jobs, datasets, or test cases) so the schema does not depend on `gw` terms.

Use `ui-mockups` for the interactive workbench. A preset demonstration with fabricated data must say so; it is not a verified Current view. Before migrating a real command, compare the preview to its formatter on identical fixtures. Acceptance selects a visual contract, not proof of terminal or agent behavior.

Open `../assets/preset-preview.html` for the bundled reference demonstration. It covers action/status rows, phases, test nesting, modes, widths, color, and ASCII on fabricated single-cell identifiers. Its Copy action preserves logical lines. Browser rendering, Unicode cell widths, tables, and terminal capability detection still require consumer-side verification; the page is not a terminal emulator or a production formatter.

After editing the bundled page, run its dependency-free Node.js 18+ check: `node <skill-directory>/scripts/check-preset-preview.cjs`. It exercises 2,560 fixture combinations with a simulated DOM, checking widths, gaps, modes, nesting, and copied tokens. It does not replace browser or terminal inspection.
