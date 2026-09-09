---
title: GPT second-opinion review via Codex CLI
created: 2026-07-10
author: claude
updated: 2026-07-12
---

# GPT second-opinion review via Codex CLI

How to get an OpenAI model (GPT-5.6) to review work done in a Claude Code session — both sides running on subscriptions, no API billing. Validated 2026-07-10 with codex-cli 0.144.1.

## How it works

Claude Code (Claude subscription) shells out to headless Codex (`codex exec`), which inherits the cached ChatGPT-subscription login. One-time prerequisite, already done on this machine:

```powershell
codex login          # browser OAuth; verify with: codex login status → "Logged in using ChatGPT"
```

## In practice

### Inside a Claude Code session (typical)

Just ask, in plain language:

> Have GPT review my uncommitted changes.
> Get a second opinion from GPT on the last commit.

Claude runs the matching command below and reads the verdict back into the session, so it can act on (or push back against) the findings.

### The commands (also usable directly in a terminal)

```powershell
# Review staged + unstaged + untracked work
codex exec review --uncommitted --ephemeral -o verdict.md

# Review everything on this branch vs a base branch
codex exec review --base master --ephemeral -o verdict.md

# Review one commit
codex exec review --commit <sha> --ephemeral -o verdict.md

# Ad-hoc question with custom prompt (strict read-only, context via stdin)
git diff | codex exec --sandbox read-only "Review this diff for correctness. Max 5 bullets."
```

## Quirks

- `--commit <sha>` cannot be combined with a custom prompt — use the default review prompt or the generic `codex exec` form.
- stdout is the full session transcript; `-o <file>` captures just the final verdict.
- `codex exec review` runs with `sandbox: workspace-write` by default; use the generic `codex exec --sandbox read-only` form when the reviewer must not be able to write.
- Codex reads this repo's `AGENTS.md` and skills on its own (context-aware reviews, slightly more quota per run).
- Known wart on this machine: the Windows sandbox helper (`codex-windows-sandbox-setup.exe`) is missing, so Codex's internal shell calls error and it falls back to its Node REPL. Harmless transcript noise; `codex doctor` reports healthy.
- Large diffs blow Codex's context — scope with `git diff -- <path>` when reviewing big changes.

## Worked example (from validation)

`codex exec review --commit 9e07ee1` returned a real P2 finding: the scorer-corroboration rule added to `skill-maintenance` restricts refutation evidence to the skill file itself, which cannot disprove lint findings that depend on sibling artifacts (`HISTORY.md`, `UPSTREAM`, manifest state). Follow-up candidate for the skill.
