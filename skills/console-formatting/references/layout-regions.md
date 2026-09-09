# Layout — the region catalogue

The eight regions in canonical order, with what each is for and how it renders. Read while writing a command's output, once its archetype is chosen (`layout-choosing.md`).

## Region catalogue


The canonical regions, in tier-3 order. Names carry meaning — when you emit `summary` it should be counts, when you emit `needs attention` it should be things-to-fix — so a reader who learns the convention can read any command without the manual. Drop any a command doesn't need; a pipeline tool may add its own (`plan`, `verify`).

---

## 1. description


One short sentence — six-to-eight words — stating what the command does in plain words. Body line indented to col 2 under the heading. Tier 2+ only — skip it on a normal run, where the reader just typed the command and knows what it does.

```
Description
  Reinstall vendored skills that diverged from upstream.
```

## 2. steps


Only when the body splits into more than one phase (e.g. fetch → install, survey → reinstall). Numbered list under the heading; each step name maps directly to a body banner below.

```
Steps
  1. fetch upstream repos
  2. install manifest entries
```

Skip this region for single-phase commands.

## 3. settings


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

## 4. body — sectioned per-entry lines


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

## 5. summary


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

## 6. needs attention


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

## 7. done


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

## 8. examples (help-time)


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

---
