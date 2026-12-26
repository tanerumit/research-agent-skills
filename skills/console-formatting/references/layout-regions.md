# Layout: surfaces, tiers, and regions

What a command prints and in what order: the two surfaces, the help page, how much output a command has earned, which regions its archetype implies, and the catalogue of regions. `style.md` owns how each element looks.

> **Older examples.** Some examples below predate the Plain preset. Where they differ from `style.md`, the preset wins: the receipt under `Done` carries a bold verdict and its metrics; a status tally reads `N ok · N warn · N fail · Verdict` with no `Done`; an action no-op is one line with no receipt heading; fix and next instructions are blue; quiet mode drops success receipts. Helper output is described as the helpers currently behave.

## Two surfaces: help-time and run-time

A CLI has two output surfaces, and they follow different rules:

- **Help-time** — what `--help` prints. Static, argparse-rendered. Keep it lean: let argparse own `usage:` and `options:`, and add only the one thing argparse can't — concrete `examples:`. Covered in **Help-page layout** directly below.
- **Run-time** — what the command prints while it executes. Dynamic, hand-rendered with the region menu and the strict anchors (heading hierarchy, indent ladder, glyphs). The rest of this file covers the run-time surface.

**Run-time group / region headings are bold Title Case, no decoration** — the group-heading style of `codex doctor` (`Environment`, `Configuration`, `Background Server`). Nested labels one level deeper stay lowercase: sub-section labels (`inputs:`, `flags:`) keep their trailing colon, while subject / check identifiers retain their original case. **Help-time headers are the exception** — they are argparse's own, rendered lowercase with a trailing colon (`usage:`, `options:`, and the `examples:` epilog) — because restyling argparse's headers fights the framework for no gain and surprises users who already know argparse help. So: Title Case at run time, argparse-lowercase at help time.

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

## Layout — choosing what to emit

How much output a command has earned, which regions its archetype implies, and what order the reader needs them in. Read when deciding a command's content, before laying out its regions.

### The escalation ladder

Start at the lowest tier that does the job and climb only when a command earns it. The rule under every rung: **every region must answer a question the reader has right now.** `description` almost never does on a real run; `settings` does for a dry-run; `summary` / `needs attention` / `done` usually do.

**Tier 0 — one line.** A trivial command needs no regions. Emit a single result or affirmation line and stop.

```
= notes/ already clean — nothing to do
```
```
+ wrote 3 files · 120ms
```

**Tier 1 — the core (the default).** What happened + what to act on + the receipt. Most commands belong here. On a problem run, `needs attention` **leads** — the fix has to be visible without scrolling (see **Reader-first ordering** below):

```
Needs Attention
  ! 2 notes missing required frontmatter
    - notes/daily/2026-06-01.md
  → fix: brain notes fix

Summary
  notes:  = 42 clean · ! 2 need frontmatter

Done
  [report]  elapsed: 120ms
```

On a clean run, `summary` leads and there is no `needs attention`. `needs attention` appears only when something needs acting on; `done` collapses to a Tier-0 line for the simplest commands.

**Tier 2 — add a region only when it's earned.** `settings` when the reader needs to see *what drove the run* (dry-runs, syncs, audits); `steps` for multi-phase commands; `description` only when the output is read detached from the command (CI logs, captured reports — rare).

```
Settings
  mode  dry-run  will report only, no writes

Summary
  skills:  + 3 would create · = 60 unchanged

Done
  [dry-run]  elapsed: 200ms
  → details: rerun with --verbose
```

**Tier 3 — full report / router.** The full region set (`description`, `steps`, `settings`, `body`, `summary`, `needs attention`, `done`) plus `section_banner` phase markers, for genuinely complex multi-phase tools. Order the emitted regions by **Reader-first ordering** below. The catalogue further down documents every region; a tier-3 command may use all of them, a tier-1 command three.

### Archetype → regions

Tiers describe *how much* a command emits; archetypes name *what kind* of command it is and fix *which* regions it emits. Pick the archetype, emit its `always` regions, add an `optional` region only when it has content.

| Archetype | Tier | Use | Always emits | Optional |
| --------- | ---- | --- | ------------ | -------- |
| trivial | 0 | single result or affirmation | result line | — |
| simple | 1 | what happened + what to fix + receipt | summary, done | headline, needs attention |
| contextual | 2 | dry-run / sync / audit | summary, done | settings, steps, headline, needs attention |
| report / router | 3 | multi-phase / full report | body, summary, done | description, steps, settings, headline, needs attention; one `section_banner` per phase + a final aggregate summary |
| status | — | read-only health / inventory | summary-or-table, done | needs attention, notices (**no** top headline — verdict rides the done line; `--json` required) |
| dispatcher | nav | noun/verb landing page | title+desc, usage, groups-or-verbs, examples/try | — |

`summary-or-table` is the status body: **pills** for a handful of kinds, a **table** when there are many subjects or more than two metric columns (see **status archetype** below). The dispatcher landing is a navigation surface, covered under **Multi-command dispatchers**.

### Reader-first ordering

Start at the lowest tier, but once a command runs, order its regions so the reader's current question is answered first. Ordering depends on whether the run is clean or has something to act on:

| Run | Order |
| --- | ----- |
| clean | `summary` (or table) → `notices` (if any) → `done` |
| problem (simple / report) | (`headline`) → `needs attention` → `summary` → `notices` → `done` |
| problem (status) | `needs attention` → `summary`/table → `notices` → `done` |

`headline` is parenthesised because it is earned, not mandatory: emit it when a pass/fail count is worth a one-line TL;DR; a lean command can lead straight with `needs attention`.

**When something needs action, lead with `needs attention`** so the fix is visible without scrolling. This overrides the catalogue's menu order (which lists `summary` before `needs attention`). Counts and the receipt follow.

**State the verdict once (`verdict_home`).** The one-line verdict — `2 of 7 need attention` (red) or `all clear` (green) — has exactly one home:

- **simple / report** — the done line is a bare `mode_badge + elapsed`, so put the verdict in a `headline` at the very top. On a long report it is the TL;DR you should not scroll for.
- **status** — the done line already carries the verdict (`all clear · 120ms` / `2 of 7 need attention · 19.6s`), so **omit the top headline**; `needs attention` still leads, so the fix stays scroll-free. Stating it both top and bottom is an anti-pattern.

**Frame the run (`output_framing`).** One blank line before the first printed line (above any `strict`/mode preamble) and one after the last, owned by the dispatcher; `style.md` § Vertical rhythm defines the frame and its exemptions.

## Layout — the region catalogue

The eight regions in canonical order, with what each is for and how it renders. Read while writing a command's output, once its archetype is chosen (`layout-regions.md`).

### Region catalogue

The canonical regions, in tier-3 order. Names carry meaning — when you emit `summary` it should be counts, when you emit `needs attention` it should be things-to-fix — so a reader who learns the convention can read any command without the manual. Drop any a command doesn't need; a pipeline tool may add its own (`plan`, `verify`).

### 1. description

One short sentence — six-to-eight words — stating what the command does in plain words. Body line indented to col 2 under the heading. Tier 2+ only — skip it on a normal run, where the reader just typed the command and knows what it does.

```
Description
  Reinstall vendored skills that diverged from upstream.
```

### 2. steps

Only when the body splits into more than one phase (e.g. fetch → install, survey → reinstall). Numbered list under the heading; each step name maps directly to a body banner below.

```
Steps
  1. fetch upstream repos
  2. install manifest entries
```

Skip this region for single-phase commands.

### 3. settings

The inputs that determine what the command will do, split into two labelled sub-sections: `bold("inputs:")` (col 2) for paths and configuration sources, `bold("flags:")` (col 2) for runtime knobs. Their bodies indent to col 4. Earn this region at Tier 2 — a dry-run, sync, or audit where the reader needs to see what drove the run; skip it on a simple command.

```
Settings
  inputs:
    sources        scripts/external/sources.yml
    external_root  ~/workspace/external  (via sources external_root:)
    skills_dir     skills/_external

  flags:
    fetch   on       will pull/update upstream clones first
    force   off      will not overwrite skill dirs without matching UPSTREAM
    mode    dry-run  will report only, no writes
    filter  quarto-authoring  limited to 1 target name(s)
```

Rules for `inputs:`:

- Sub-section label at col 2, body items at col 4.
- Label in `dim`, value rendered through `fmt_path`.
- Always show *which* config layer won when there's precedence (env > file > default). Append a `dim("(via …)")` hint.

Rules for `flags:`:

- Three columns, aligned: `dim(name)`  `coloured(state)`  `dim(description)`.
- Colour the state cell to encode meaning at a glance: `green` = "doing the thing this run" (fetch on, mode apply), `yellow` = "deferred / non-default override" (mode dry-run, force on, fetch off), `dim` = "off / default" (force off), `cyan` = "scoped to a subset" (filter).
- The description is one short clause stating what the *current* state means in practice — not what the flag does in the abstract. Tense it as "will X" / "will not X" so the user reads it as a prediction of this run.

### 4. body — sectioned per-entry lines

One heading per section. Two shapes depending on whether `steps` was emitted:

**Multi-step commands.** `step n/m <label>`, then a detail line at col 2 if there's metadata to show (count, scope).

```
step 1/2  fetch upstream repos
  3 repo(s)
  ▸ acme/widgets
    ~ update ~/repos/acme/widgets
  …

step 2/2  install manifest entries
  67 entries
  + widget-core  (acme/widgets/components/widget-core)  pinned=6efe32c
  …
```

**Single-phase commands.** Heading without the `step n/m` prefix — just the label.

```
Install
  67 entries
  + widget-core  …
```

Pick one shape per command — don't mix step headings and plain headings in the same run. Rule of thumb: if `steps` was emitted, every body heading uses `step n/m`; otherwise none of them do.

Per-entry detail (the `+ name …` lines) appears **only in `--verbose` mode**. Default mode shows the `summary` counts instead and points at `--verbose` for the listing.

Glyph vocabulary and its ASCII fallback: `colour-and-glyphs.md`.

### 5. summary

The compact per-kind counts line. One row per kind (skills / agents / generated / cleanup), each row a `dim(" · ")`-joined pill of `<glyph> <count> <verb>` cells.

```
Summary
  agents:     + 2 created · ~ 8 re-pointed
  skills:     + 1 would create · ~ 42 would re-point · = 8 unchanged (hidden)
  generated:  = 8 already current
  cleanup:    ! 2 orphans · x 3 broken
```

Wording rules:

- "Unchanged" tail varies by mode: `already current` in verbose; `unchanged (hidden)` in default — the parenthetical tells the user the detail is suppressed.
- Use "would create" / "would re-point" (future tense) in dry-run, "created" / "re-pointed" (past tense) in apply.
- The `cleanup:` row signals "there's a `needs attention` block below" so the reader knows to look.

Suppress this region in `--quiet` and `--json` modes.

### 6. needs attention

Errors, conflicts, drift — anything the user must act on. On a problem run it **leads** (before `summary`, see **Reader-first ordering**) so the fix is visible without scrolling. Each block ends with a `→ fix: <command>` hint pointing at the exact command to run.

```
Needs Attention
  orphans — no longer in manifest; remove with `... --prune`.
    skills
      - .gitkeep  [.claude]
      - writing-skills  [.claude]

  broken — symlink target missing; remove with `... --prune`.
    skills
      - design-doc  [.claude]
      - task-pack  [.agents]

  → fix: brain refresh --agent-system --prune
```

Indent ladder inside the block: section label (`orphans —`) at col 2, kind label (`skills`) at col 4, items at col 6.

Always shown when non-empty, including in `--quiet` (since this is the only region quiet mode keeps besides `done`). For separate warning streams that aren't tied to entries (e.g. "this skill marked inactive"), open a `notices` region with the same indent rules and the `!` glyph.

### 7. done

Heading followed by one line: **mode badge** (`[dry-run]` yellow / `[apply]` green via `mode_badge(dry_run)`) + elapsed wall time (`elapsed_str(...)`).

```
Done
  [apply]  elapsed: 2m14s
  → details: rerun with --verbose to list the 67 created skills
```

The `→ details:` hint appears in default mode when there's substantive change detail behind `--verbose`. Drop it in verbose (already showing everything) and quiet (suppressed).

If a command was skipped or failed and the `summary` counts already captured that, the `needs attention` block above it carries the per-entry reasons — `done` doesn't need a recap.

For converted / multi-phase per-entry items, use tree characters (`├─` for non-last sub-action, `└─` for last) to read sub-steps as belonging to the parent line:

```
  + inputs/paper.pdf  (pdf)
    ├─ converted → outputs/managing-population-and-drought-risks-managing-population-and-drought-risks-kasprzyk-2009.md
    └─ fm:added
```

For commands with a slow dependency (heavy conversion, large model load, network fetch), emit a pre-flight notice to **stderr** before the slow op so the reader knows it's working and not hung:

```
  ~ rendering input.tex via pdflatex (may take a few minutes)...
```

Put it on stderr, not stdout, so it doesn't pollute structured output (`--json`) or break parsing pipelines.

### 8. examples (help-time)

Argparse epilog only — printed at the bottom of `--help`, never on a real run. Use `examples_epilog(*lines)` to build the block; each line is one concrete invocation with a short trailing comment. A `--help` lander gets concrete copy-paste, not just flag descriptions.

```
examples:
  mytool                              run on the default target
  mytool path/to/item                 run on one item
  mytool --dry-run                    preview only
  mytool --verbose                    list every per-item action
  mytool --json                       machine-readable output
```

The header is lowercase `examples:` to match argparse's own `options:` and `positional arguments:` section headers — on an argparse-rendered page, one uniform `header:` style reads cleaner than a decorated banner. The trailing colon marks it as a help-time, argparse-rendered header; run-time region headings, by contrast, are bold **Title Case** with no colon. `examples_epilog()` renders it with `bold()`, mirroring how the help formatter bolds argparse's native headers: bold lowercase in a terminal, plain `examples:` when colour is off.

Pair with `formatter_class=argparse.RawDescriptionHelpFormatter` so the header renders intact through argparse.
