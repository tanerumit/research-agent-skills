# Layout — choosing what to emit

How much output a command has earned, which regions its archetype implies, and what order the reader needs them in. Read when deciding a command's content, before laying out its regions.

## The escalation ladder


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

## Archetype → regions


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

## Reader-first ordering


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

**Frame the run (`output_framing`).** Open with one blank line before the first printed line (above any `strict`/mode preamble) and close with one blank line after the last printed line, so the run reads as one block set off from the prompt. The trailing blank rides the `→ next:` hint (the genuine last line); a run with no hint (`quiet`) or no styling (`json`) is not framed. In a dispatcher, the command owns the leading blank and the dispatcher owns the trailing blank when it appends the hint. Framing blanks belong to the whole run — they are additional to the per-region blank-line rules.
