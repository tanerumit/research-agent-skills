# Brain workflow profile

Load this profile only when the target repository root contains `brain.py`,
`artifacts/workflow-runs/`, and the owned `brain-agent-system` skill.

The canonical brain workflow sources, per-workflow gates, CLI, closeout rules,
and brain-only invariants live in
`brain-agent-system/references/skill-gen-and-role-gen.md`. Resolve that path
through the active skill catalog; it is intentionally not a sibling reference
of `workflow-driver`.

For brain runs:

- Read the canonical brain binding before dispatching a `skill-gen` or
  `role-gen` stage.
- Use `brain workflows --<name> {start|status|list|validate} <slug>` as defined
  by that binding.
- If a generated runtime identity is missing, run
  `brain refresh --agent-system`, then recheck it.
- Preserve every brain-only gate and closeout invariant from the canonical
  binding; this profile does not restate or fork them.

Outside a detected brain checkout, none of these commands or paths apply.
