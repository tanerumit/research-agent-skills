# Design principles — deciding *what* a command says

The `layout-*.md` files cover the mechanics (frame, regions, command shapes) and `api-core.md` / `api-helpers.md` the helpers. This file is the layer above both: the editorial judgment a senior CLI designer applies to decide **what a command shows, what it hides, and what's honest**. Read it when a command's output is technically correct but *hard to live with*: a wall of unchanged state, a summary that contradicts the body, a multi-second silence.

The throughline: **the reader has two questions after almost any command — "did anything change?" and "is anything wrong?" Answer those first, in one glance, every time.**

The examples below use a few generic commands — a dependency sync, a formatter, a multi-phase build — so they transfer to any tool. Substitute your own nouns.

## The core split: act vs report


Decide which kind of command you're designing before you design its output — it sets everything below.

- **Action commands** (`sync`, `install`, `build`, `deploy`, `format`, `migrate`, `clean`) *do* something. Their output is **diff-first**: lead with what changed and what broke; collapse the steady state. The full inventory is reference, not status — it moves behind `--verbose`.
- **Report commands** (`status`, `list`, `show`, `search`, `diff`) *show* something. Here the inventory/health **is** the point — render it well (grouped, aligned), but it isn't a diff.

Most "this output is exhausting" problems are an action command printing like a report.

---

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

Place it at an **edge** — a top headline or the bottom of the summary — not reconstructed from a table mid-screen. State it **once**, top *or* bottom, never both (see `layout.md` § verdict_home). This is what makes tools like `gh`, `ruff`, and `uv` feel decisive instead of chatty.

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

Show **location** with the subject when it disambiguates (`▸ api (services/api)`), and align those too. Compute alignment on *plain* (ANSI-stripped) width — colour codes must never skew a column (see `primitives.md`).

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

---
