# Design principles — deciding *what* a command says

The `layout-*.md` files cover the mechanics (frame, regions, command shapes) and `module.md` / `module.md` the helpers. This file is the layer above both: the editorial judgment a senior CLI designer applies to decide **what a command shows, what it hides, and what's honest**. Read it when a command's output is technically correct but *hard to live with*: a wall of unchanged state, a summary that contradicts the body, a multi-second silence.

The throughline: **the reader has two questions after almost any command — "did anything change?" and "is anything wrong?" Answer those first, in one glance, every time.**

The examples below use a few generic commands — a dependency sync, a formatter, a multi-phase build — so they transfer to any tool. Substitute your own nouns.

## The core split: act vs report

Decide which kind of command you're designing before you design its output — it sets everything below.

- **Action commands** (`sync`, `install`, `build`, `deploy`, `format`, `migrate`, `clean`) *do* something. Their output is **diff-first**: lead with what changed and what broke; collapse the steady state. The full inventory is reference, not status — it moves behind `--verbose`.
- **Report commands** (`status`, `list`, `show`, `search`, `diff`) *show* something. Here the inventory/health **is** the point — render it well (grouped, aligned), but it isn't a diff.

Most "this output is exhausting" problems are an action command printing like a report.

## 1. Diff-first defaults

A routine action run should be **one calm line per subject** when nothing changed:

```
▸ web-app (packages/web)   48 deps   ✓ up to date
```

Lead with the delta when something *did* change, and list only what changed — not the whole set:

```
▸ web-app   48 deps
    + added    is-odd · left-pad
    ~ updated  lodash
```

A no-op must be **quiet** — `terraform plan` says "No changes", `brew upgrade` says "already up-to-date". The failure mode to design against: a routine sync that prints all 200 unchanged dependencies every time. Collapse that to one `✓ up to date` line; the inventory doesn't disappear, it moves to `--verbose`.

## 2. The honest unit of change

Report the unit that **actually** varies, not a proxy that's always "all." A formatter that rewrites every file every run shouldn't claim "240 files formatted" — it's 240 every time, which is noise. The honest unit is the file whose **content changed**:

```
240 files   ✓ already formatted
    ~ src/api/client.ts
    ~ src/api/types.ts
```

A dependency installer that re-resolves the whole tree every run should report the package whose **version moved**, not "48 installed":

```
48 deps   ✓ up to date
    ~ lodash   4.17.20 → 4.17.21
```

Corollary: **never claim a change when nothing moved.** A summary reading `240 reformatted` next to a body reading `already formatted` is a contradiction the reader has to reconcile. Pick the true unit and both agree.

## 3. Colour carries the delta

Colour each item by its change state — **green = new/added, cyan = changed, dim = unchanged** — so a list stays *pure names* and the eye reads the diff from colour alone. Don't print a `2 changed` count **and** re-list the names; the colour already says which two. This is what lets one grouped inventory double as a change view with zero extra ink, and the reader learns the colour vocabulary once across diff, list, and summary.

## 4. Lead with a verdict

One decisive line, **glyph coloured by the worst state, the rest dim**, graspable in under a second without reading the table:

```
✓ passed                      ✓ up to date            (clean)
⚠ passed · 1 warning          (soft problem)
✗ 3 failed                    (hard failure)
```

Place it at an **edge** — a top headline or the bottom of the summary — not reconstructed from a table mid-screen. State it **once**, top *or* bottom, never both (see `layout-regions.md` § verdict_home). This is what makes tools like `gh`, `ruff`, and `uv` feel decisive instead of chatty.

## 5. Group long lists by a meaningful key

A flat 60-item list is a wall. Bucket it by a **domain-meaningful key** — type, directory, status, owner — one group per line, so the reader scans ~15 labels instead of 60 names:

```
ui      Button · Card · Modal · Tooltip
data    useCache · useFetch · useStore
auth    login · logout · session
```

Order groups by a **canonical order** (a defined sequence, a severity, a pipeline stage) when one exists, not alphabetical — meaning beats lexicography. And surface the **gap bucket** (`uncategorized`, `untyped`, items missing the key) as a gentle TODO in **yellow**, not hidden and not dim — an absent key is a thing to fix, not neutral metadata.

## 6. Two-tier disclosure: `default` → `--verbose`

Exactly two tiers carry the human story:

- **`default`** — the diff / the calm verdict (principles 1–4).
- **`--verbose`** — the full grouped inventory (principle 5).

Resist inventing a third flag (`--list`, `--detail`, `--full`) — it splinters the model. `--quiet` (problems only) and `--json` (machine) are orthogonal modes, not a third tier. Whatever a command hides by default must be exactly one flag away, never gone.

## 7. Align metadata into columns

Numbers and paths the eye scans **down** should live in a **column**, not mid-sentence. Right-align timings; pad the subject cell so counts line up across rows:

```
fetch    142 files · ~ 3 changed       1.2s
build    12 targets · ✓ ok             840ms
test     86 cases · ✗ 1 failed         4.1s
```

Show **location** with the subject when it disambiguates (`▸ api (services/api)`), and align those too. Compute alignment on *plain* (ANSI-stripped) width — colour codes must never skew a column (see `module.md`).

## 8. Carry scale on the section header

A phase/section header should state its **scale** at a glance, so the reader knows the size of what follows before reading it:

```
▌ FETCH  · 142 files
▌ BUILD  · 12 targets
```

Cheap context (a count) on the header beats making the reader infer it from the body.

## 9. Live feedback for slow phases

Any phase that runs longer than ~1–2 s with no output **reads as hung**. Show a progress bar — TTY-only, suppressed under pipe / `--json` / `--quiet`, with a plain fallback (`progress.md`). A long download or build step goes from "is it stuck?" to a visible `7/10 done · 6 s`. This is the single biggest *feel* lever for any command with a slow step.

## 10. One home per fact (no redundancy)

If the summary states a count, the body shouldn't restate it; if colour carries "new", a `+N new` label beside the green names is redundant. Every fact gets **one home**. The smell to watch for: a per-phase counts line that a combined summary repeats two lines later — drop whichever the reader doesn't need where they are.

## 11. Accent discipline

**Cyan is structure** (`▸ ▌ →`). **State colours** (green / cyan / red / yellow) are state. Within one view, never let two accents compete for "look here" — the eye should land on the one thing that changed or broke, not a carnival. If a colour already means two things in your vocabulary (e.g. cyan as both a structure glyph and a "changed" state), treat that as a constraint to respect, not licence to add a third accent.

## 12. Fix hints that actually run

An error or drift block ends with `→ fix: <command>` — and that command must be a **real, working invocation**, copy-pasteable as-is. A hint that advertises a flag the parser rejects (e.g. `--fix-all` when only `--fix` exists) is worse than no hint: it erodes trust in every hint the tool prints. Test the hint the same as the code.

## Writing the layout contract

The five-step procedure for new or materially revised command layouts, plus the migration checklist. Read before changing a material output surface; wording-only corrections use affected-output inspection.

### Write the layout contract before code

For a new or materially revised CLI surface, settle the information hierarchy before choosing individual `print()` calls. The deliverable is a compact layout contract: a semantic map and styling plan, plus an interactive preview when it materially improves review or avoids expensive implementation iteration. It is a working design aid, not a separate document.

Inspect affected output without a new layout gate for a one-line command or wording-only correction. For a small refinement, map only the affected subtree. Expand to the full command only when the change introduces a new surface, mode, or multi-phase hierarchy.

#### Step 1 — define the behavioral frame

Resolve `style.md` first: name the inherited tree-wide preset, its shared formatter, and any documented overrides. Step 3 maps semantic roles onto that preset; it does not reopen colors, spacing, or heading choices per command.

State four things in a few lines:

1. **Archetype:** action, report/status, or dispatcher.
2. **Primary question:** what the reader needs to learn first.
3. **Modes:** default, `--verbose`, `--quiet`, and `--json` where supported.
4. **Representative states:** clean, changed, warning, and failure — only the states that materially alter the output.

This prevents styling a screen before deciding what the command is supposed to communicate.

#### Step 2 — map the semantic layout

List each visible element and give it one parent. Use CLI-equivalent hierarchy terms; they describe visual semantics, not literal Markdown:

| Semantic role | Typical CLI element |
| --- | --- |
| Title / subtitle | run identity and optional context |
| Phase / region | workflow boundary and content group |
| Subject / operation / nested check | rows at columns 2 / 4 / 6 |
| Body | paragraph, detail row, item, or nested evidence |
| Block | needs-attention, warning, or structured error group |
| Receipt/footer | verdict, elapsed time, tally, or next-step hint |
| Machine envelope | `--json` representation with no human styling |

Use this minimal overview table:

| Element | Content/job | Level | Parent | Modes/states |
| --- | --- | --- | --- | --- |
| `Build` | phase boundary | Phase | command | default, verbose |
| `api` | subject summary | Subject | Build | default, verbose |
| `compile` | operation result | Operation | api | default, verbose |
| diagnostic | actionable evidence | Body/block | compile | problem only |
| final tally | verdict + total elapsed | Receipt | command | default, verbose |

Name structure before styling. If two elements cannot be assigned distinct levels or parents, the output model is not ready to implement.

#### Step 3 — propose styling by semantic level

Map elements onto the preset; do not propose new styling per command:

| Element/level | Shape/helper | Indent | Marker/state | Weight/case | Colour | Spacing, wrapping, metadata |
| --- | --- | ---: | --- | --- | --- | --- |
| Phase | preset phase | 0 | preset | preset | preset | preset spacing |
| Subject | subject/check | 2 | vocabulary | normal | role map | aligned summary |
| Operation | nested row | 4 | vocabulary | normal | role map | owned timing |
| Nested check | nested row | 6 | vocabulary | normal | role map | preset spacing |
| Evidence | key/value | 4–8 | none | normal | gray | wrap under value |
| Receipt | tally/done line | 0–2 | optional | bold verdict | neutral | verdict once |

The role map means blue identity, gray supporting text, and separately colored semantic markers. For tables, attach the column schema from `table-semantics.md`; supporting identifiers stay gray. Preserve identifier casing. Headings and totals do not inherit the worst row's color; a marker or explicit state cell owns severity.

Apply these checks while filling the table:

- **Hierarchy first.** Indent, marker, weight, and spacing establish nesting; colour reinforces meaning but does not carry hierarchy alone.
- **One glyph, one meaning.** Reuse the command's chosen vocabulary rather than inventing a marker for each line.
- **Metadata belongs to its owner.** Put timing on the highest row whose work it measures. Show child timings only when comparing child duration is useful.
- **One parent per line.** A detail row cannot visually compete with its subject or appear at the same indent as its container.
- **Mode changes preserve semantics.** `--verbose` reveals detail; it does not redefine hierarchy. `--json` carries the same facts without styling.

#### Step 4 — publish the interactive preview

When a mockup is significantly cheaper than implementation and iteration, use `ui-mockups` to build, publish, and inspect the interactive HTML preview. Pass it the semantic map, styling plan, relevant states and modes, and the fabricated scenario to compare. Its `references/terminal-preview.md` owns the page structure, controls, rendering fidelity, and browser handoff.

When using a preview, inspect it before production output edits. Confirm that the Current view matches the real formatter for the same fabricated scenario, then record the chosen Proposed variant. This skill retains the layout coherence and acceptance decisions; `ui-mockups` prepares the page.

The preview earns its cost when a real surface sits behind a slow run: one round of iteration on production code costs a run, while the page redraws on a click. A reader who can flip the states sees the ones a fixed capture hides, such as the widest row, the empty case, and the narrow terminal.

#### Step 5 — coherence gate, then implement

Answer these questions against representative rendered output or, when used, the published preview:

- Does every line have one semantic level and one parent?
- Are title, phase, region, nested rows, evidence, and receipts distinguishable?
- Is the command vocabulary consistent and the verdict stated once?
- Are timings and counts attached to the rows that own them?
- Do clean and problem states preserve the same hierarchy?
- Do quiet and JSON modes remove presentation without losing required facts?

Honor explicit user requests to review before implementation. Otherwise existing implementation authorization permits selecting and recording a variant after inspection; the preview itself adds no permission gate. Communicate material design choices and resolve genuinely missing requirements.

Implementation reproduces the chosen layout. Where production cannot — a value is wider than fabricated, a state the preview never offered turns out to exist — report the divergence and update the layout contract; republish when a preview was used. If the design itself must move, update and communicate the contract first. This keeps design decisions visible instead of discovering them through repeated patch-and-review cycles.

### Applying it to an existing command (migration checklist)

Walk a command's `default` / `--verbose` / `--quiet` / `--json` output against this list:

- [ ] **Layout contract first** — affected semantic map and styling plan; preview inspected when useful, and any explicitly requested acceptance obtained before code?
- [ ] **Act or report?** If it acts, is the default **diff-first** (not a full-state dump)?
- [ ] **No-op is calm** — a single `✓ up to date` line, no inventory?
- [ ] **Honest unit** — the reported delta is the thing that actually varies, and body and summary agree?
- [ ] **Colour carries the delta** — items coloured by state; no count *and* list saying the same thing?
- [ ] **Verdict once** — decisive, glyph-coloured, at an edge?
- [ ] **Long lists grouped** by a meaningful key, canonical order, gap bucket in yellow?
- [ ] **Two tiers** — full inventory exactly one flag (`--verbose`) away?
- [ ] **Columns aligned** — timings / counts / paths scannable down a column, computed on plain width?
- [ ] **Scale on the header** for multi-subject / multi-phase output?
- [ ] **Slow phase** (>~1–2 s) has a progress bar with non-TTY fallback?
- [ ] **One home per fact** — no count restated?
- [ ] **Accents disciplined** — one accent for structure, state colours for state?
- [ ] **Fix hints run** — every `→ fix:` is a working command?
- [ ] **Content wraps** at `content_width()` — long lines wrap rather than sprawl on a wide terminal?

A multi-phase **sync** command (fetch → apply, each phase diff-first, a calm verdict, the full inventory behind `--verbose`) is the canonical worked example exercising every principle above — build or read one before migrating others.
