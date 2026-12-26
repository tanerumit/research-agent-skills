# Task guides and troubleshooting

Use for readers who already have a goal. Use the tutorial-authoring reference instead when learning through a controlled example is the primary outcome. Link method explanations and exhaustive reference at decision points rather than embedding them in every procedure.

## Task guides

1. State the goal and observable result in the reader's terms.
2. Give prerequisites that change feasibility: supported version, inputs, permissions, environment, required earlier steps, and material download, compute, or storage costs.
3. Present the shortest complete sequence through supported entry points. Explain consequential choices before the command that uses them. Mark placeholders and their allowed meaning.
4. Show how to recognize success: output location, meaningful output fields, or an existing check. Separate successful execution from scientific adequacy; link applicable evaluation and limits.
5. Provide recovery for likely failures and the next useful task. State overwrite or destructive effects before the relevant step; do not prescribe broad cleanup as routine recovery.

Keep alternative environments or workflows separate when branching would obscure the main path. Distinguish runnable commands from pseudocode and examples using retained outputs. Keep configuration and API reference authoritative elsewhere; link it rather than copying a complete default configuration.

## Troubleshooting

Start from a recognizable symptom or error message. Record the affected versions and conditions when known. Distinguish an established cause from a hypothesis; do not turn one incident into a universal rule.

For each useful entry, connect:

- **Symptom:** what the reader observes and which task is blocked.
- **Diagnosis:** the smallest safe check that distinguishes plausible causes, including expected evidence.
- **Remedy:** the action justified by that evidence, its consequences, and any recovery precautions.
- **Confirmation:** how to establish that the original task now succeeds.

Prefer inspectable checks before state-changing remedies. Identify unsupported combinations or missing evidence explicitly. If escalation is needed, request a minimal reproducer, software/environment versions, relevant configuration and logs, with credentials and private data removed. Route actual software defects to the implementation owner; documentation does not authorize changing code or scientific methods.

Use the documentation review reference for proportionate checks. A remedy verified in one environment must not be presented as verified across every supported platform.
