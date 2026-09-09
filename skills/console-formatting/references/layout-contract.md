# Writing the layout contract

The five-step procedure that produces a command's layout contract before any code is written, plus the checklist for migrating an existing command onto one. Read at the design gate, not during implementation.

## Write the layout contract before code


For a new or materially revised CLI surface, settle the information hierarchy
before choosing individual `print()` calls. The deliverable is a compact layout
contract: a semantic map, a styling plan, and a short preview. It is a working
design aid, not a separate design document.

Skip this gate for a one-line command or a wording-only correction. For a small
refinement, map only the affected subtree. Expand to the full command only when
the change introduces a new surface, mode, or multi-phase hierarchy.

### Step 1 — define the behavioral frame

State four things in a few lines:

1. **Archetype:** action, report/status, or dispatcher.
2. **Primary question:** what the reader needs to learn first.
3. **Modes:** default, `--verbose`, `--quiet`, and `--json` where supported.
4. **Representative states:** clean, changed, warning, and failure — only the
   states that materially alter the output.

This prevents styling a screen before deciding what the command is supposed to
communicate.

### Step 2 — map the semantic layout

List each visible element and give it one parent. Use CLI-equivalent hierarchy
terms; they describe visual semantics, not literal Markdown:

| Semantic role | Typical CLI element |
| --- | --- |
| H1 | command phase or router section |
| H2 | region, system, subject, or check |
| H3 | subsection, component, or operation under an H2 subject |
| Body | paragraph, detail row, item, or nested evidence |
| Block | needs-attention, warning, or structured error group |
| Receipt/footer | verdict, elapsed time, tally, or next-step hint |
| Machine envelope | `--json` representation with no human styling |

Use this minimal overview table:

| Element | Content/job | Level | Parent | Modes/states |
| --- | --- | --- | --- | --- |
| `Build` | phase boundary | H1 | command | default, verbose |
| `api` | subject summary | H2 | Build | all human modes |
| `compile` | operation result | H3 | api | default, verbose |
| diagnostic | actionable evidence | Body/block | compile | problem only |
| final tally | verdict + total elapsed | Receipt | command | default, quiet |

Name structure before styling. If two elements cannot be assigned distinct
levels or parents, the output model is not ready to implement.

### Step 3 — propose styling by semantic level

Describe styling once per element class rather than deciding it line by line:

| Element/level | Shape/helper | Indent | Marker/state | Weight/case | Colour | Spacing, wrapping, metadata |
| --- | --- | ---: | --- | --- | --- | --- |
| H1 phase | `section_banner()` | 0 | none or selected profile | bold Title Case | neutral | blank above/below |
| H2 subject | subject/check row | 2 | `▸` or status glyph | bold lowercase name | structural/state | aligned summary; aggregate elapsed here |
| H3 operation | nested item row | 4 | `·` or command vocabulary | normal/bold label | dim/state | no duplicate parent timing |
| Body/block | prose, detail, or `bullet()` | 4–6 | only when semantic | normal | state only | wrap at `content_width()` |
| Receipt | tally/done line | 0–2 | verdict glyph when needed | compact | worst state | verdict once; total elapsed |

Apply these checks while filling the table:

- **Hierarchy first.** Indent, marker, weight, and spacing establish nesting;
  colour reinforces meaning but does not carry hierarchy alone.
- **One glyph, one meaning.** Reuse the command's chosen vocabulary rather than
  inventing a marker for each line.
- **Metadata belongs to its owner.** Put timing on the highest row whose work it
  measures. Show child timings only when comparing child duration is useful.
- **One parent per line.** A detail row cannot visually compete with its subject
  or appear at the same indent as its container.
- **Mode changes preserve semantics.** `--verbose` reveals detail; it does not
  redefine hierarchy. `--json` carries the same facts without styling.

### Step 4 — preview representative output

Render a 6–15 line plain-text sketch before implementation. Show the default
clean state and the problem state; add a changed state only when it uses a
different structure. Keep real labels and plausible widths so alignment and
nesting problems are visible.

```text
Build

  ▸ api                         1.2s
    · compile  42/42 targets
    · test     86 passed

✓ build complete               1.4s
```

For ASCII-sensitive tools, also check the fallback markers in the sketch or a
test. Do not make mockups exhaustive; their purpose is to expose structural
ambiguity before code makes it expensive.

### Step 5 — coherence gate, then implement

Proceed when the contract answers yes to these questions:

- Does every line have one semantic level and one parent?
- Are H1, H2, H3, body, blocks, and receipts visually distinguishable?
- Is the command vocabulary consistent and the verdict stated once?
- Are timings and counts attached to the rows that own them?
- Do clean and problem states preserve the same hierarchy?
- Do quiet and JSON modes remove presentation without losing required facts?

If the implementation must diverge, update and communicate the contract first.
This keeps design decisions visible instead of discovering them through repeated
patch-and-review cycles.

---

## Applying it to an existing command (migration checklist)


Walk a command's `default` / `--verbose` / `--quiet` / `--json` output against this list:

- [ ] **Layout contract first** — semantic map, styling plan, and representative preview agreed before code?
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
