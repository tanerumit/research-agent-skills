# Layout — cross-cutting patterns

Patterns that span the whole output rather than sitting in one region: empty states, findings lists, actionable errors, next-hints, and `--json` discipline. Read at review time, or when a command's edges feel unfinished.

## Beyond regions — patterns that span the output


### Empty-state messages

When a walk/scan finds nothing, don't print an empty body region with `total: 0 · skipped: 0`. Replace with a friendly affirmation that says *why* there's nothing to do:

```
Scan
  = target/ has nothing to process — already in the desired state

Done
  [apply]  ✓ nothing to do
```

The `=` (dim) glyph signals "already in target state"; the prose line answers "did it work?" without making the reader count zeros. For a command with nothing else to report, collapse the whole thing to a single Tier-0 line: `= target/ already clean — nothing to do`.

### Findings lists — lead with the takeaway, let the glyph carry status

When a region lists many similar findings (broken links, lint errors, drifted files), a raw dump makes the reader reconstruct the verdict. Three rules keep it scannable:

1. **Lead with a one-line headline** that answers the question before the list: `6 broken · 0 auto-fixable — each needs a manual fix`. The reader should learn the verdict without counting rows.
2. **Let the glyph carry the status; never repeat it per line.** If every row reads `✗ … no candidate (dangling)`, the red `✗` already means "broken" — drop the trailing text. Reserve per-line text for the *actionable extra*: a fixable row's proposed target, an ambiguous row's candidates.
3. **Drop classification jargon.** Internal tags (`sources/md-link`, `tier/kind`) mean nothing to the reader — cut them, or move them behind `--verbose`.

Make the `done` line and its hint **match the outcome**, never generic: `→ next: <cmd> --apply` when there's something to apply, `→ fix: edit or remove the N items above` when the reader must act by hand. Avoid a post-success hint like "verify nothing regressed" after a dry-run that changed nothing.

```
  BEFORE (cluttered)                        AFTER (headline + glyph)
links                                     links
  docs/index.md                             6 broken · 0 auto-fixable — each needs a manual fix
    ✗ sources/md-link ../a.md  no candidate
    ✗ sources/md-link ../b.md  no candidate   docs/index.md
done                                            ✗ ../a.md
links: 0 fixable, 0 ambiguous, 6 dangling       ✗ ../b.md
→ next: brain status — verify nothing …   done
                                            [dry-run]  6 broken links, none auto-fixable · nothing written
                                            → fix: edit or remove the 6 items above
```

### Actionable errors — `cli_error(action, reason, hint)`

Replace bare `stderr.write("foo: bar\n")` with the canonical structured block. Always include a `hint:` when there's a sensible next command to paste; omit only when there genuinely isn't one.

```
✗ build failed
  reason  config.yml has no `targets:` block
  → try:  add at least one target under targets:, or pass --config=other.yml
```

`✗` is red, `→ try:` is cyan, body text is plain. This format makes errors scannable in long terminal scrollback and tells the reader *how to fix it*, not just *what went wrong*.

### Next-hint after success — `next_hint(text)`

Append `→ next: <command>` to stdout after every successful run, pointing at the likely next step. A multi-command dispatcher can wire this automatically using a per-command `next:` field; standalone scripts call `next_hint()` directly at the end of `main()`.

```
→ next: mytool verify --strict
```

**Always suppress** when the run is producing machine-consumable output (`--json`, `--quiet`, redirected stdout in some pipelines). The hint would corrupt parseable streams.

### `--json` mode discipline

Any read-heavy, status-style, or sync command should accept `--json` and emit a parseable envelope when set, with all banners suppressed. Envelope shape:

```json
{
  "phase": "external",
  "mode": "dry-run",
  "elapsed_ms": 175,
  "counts": {
    "created": 67,
    "skipped": 0,
    "failed": 0,
    "unchanged": 0
  },
  "action_needed": {
    "orphans": [...],
    "broken": [...],
    "conflicts": []
  }
}
```

Required keys:

- `phase` — what ran (subcommand or scope name).
- `mode` — `"apply"` or `"dry-run"`. Mirrors the `mode_badge()`.
- `elapsed_ms` — integer milliseconds (`int(seconds * 1000)`).
- `counts` — per-kind tallies. Keys depend on the command but should match the `summary` rows.
- `action_needed` — present when the `needs attention` region ran; arrays of named items the user should act on.

Multi-phase routers can emit one envelope per phase (back-to-back JSON documents — consumers split on `}\n{`) or wrap them in a single outer envelope when output capture is feasible.

This makes the CLI composable with shell pipelines, CI gates, and aggregator commands. The console output stays human-first; JSON is the explicit opt-in for machines.

---

## Anti-patterns — do NOT


A scannable do-NOT list. Check a run against it before shipping.

- Decorative banners on a trivial (tier-0) command — emit one line and stop.
- Colour with no glyph or text cue — invisible under `NO_COLOR` and to screen readers.
- Reusing a glyph for a second meaning.
- Glyphing a broken / missing / conflicting state `~` (cyan) — `~` is benign drift; breakage is `x` (or `!` for a softer warning).
- Leading with summary counts when a failure is unresolved — lead with `needs attention` (see **Reader-first ordering**).
- Stating the verdict twice — once as a top headline and again in the done line. Pick one home per archetype (`verdict_home`).
- Printing a zeros line (`total: 0 · skipped: 0`) instead of an empty-state affirmation.
- Mixing a table and pill summaries in one region (unless one row is the total).
- Elapsed time as the most prominent content.
- Any hint or colour in `--json` output.
