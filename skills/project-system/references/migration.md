# Migrating an existing project

Load for intentional adaptation of an existing project. Read the project's own layout and the relevant `layout.md`/language reference. A coherent existing structure takes precedence; do not move files just to match a generic tree.

## Inspect and decide

Inventory affected paths, including hidden files and link targets. Find imports, tests, docs, citations, generated consumers, and external references that depend on a proposed path. Check collisions and distinguish an additive file from an overwrite, rename, or removal. Keep stable public and decision identifiers unless the user authorized their migration.

For a small authorized change, show the source/destination and risks in conversation and proceed with safe additive steps. For a larger migration whose decisions must survive sessions, use an existing task record or a short reviewable plan. The plan need only name affected paths, purpose, collision/citation risks, checks, and genuinely undecided choices. A task ID or plan file is not required solely because tracked files move.

Authorization already given for a change persists. Apply additive steps within that scope and ordinary Git workflow. Hold destructive changes or overwrites outside existing authorization, scope expansions, or unresolved external references for a specific owner decision; show the concrete affected diff first. `git-workflow` owns commit granularity and branch integration. Do not move a large file set or silently alter path-dependent consumers.

## Apply and verify

Preview the relevant Copier or file changes; do not assume `_skip_if_exists` covers every collision. Update links, imports, commands, and nearby docs with an approved move. Run the narrow documented checks first and report exact results. Where the project opts into Brain activation and its CLI is available, run the project-specific activation check after manifest changes; otherwise do not invoke Brain commands. Report intentionally retained layout differences as decisions, not errors. Close a template adoption or update with the readiness check in `scaffolding.md`.
