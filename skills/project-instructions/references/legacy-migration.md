# Legacy instruction migration and discovery

Read before migrating a `CLAUDE.md` into `AGENTS.md`, or when a runtime does not load `AGENTS.md`. The parent skill owns the rule that `AGENTS.md` is the sole project instruction file.

## Migrating `CLAUDE.md`

1. Preserve the applicable rules in `AGENTS.md`, applying the parent skill's inclusion gate rather than copying the file whole.
2. Update callers that cite the old file or its sections.
3. Retire the redundant file. Do not create an importer or symlink in its place.

## Claude Code discovery

- Claude Code must be v2.1.277 or later with AGENTS.md support enabled. Check the installed version with `claude --version` when discovery fails.
- Check ancestor `CLAUDE.md`, `.claude/CLAUDE.md`, and `CLAUDE.local.md` files: they suppress default `AGENTS.md` discovery. Resolve conflicts within the authorized scope, or report the runtime setting needed to load `AGENTS.md`.

## User-global instructions

User-global runtime installation belongs to the host adapter. Use native discovery of the shared `AGENTS.md` source there too, rather than maintaining `CLAUDE.md` importers.
