# Configuration — `.testing-policy.yml`

Load when reading, setting, or validating a repository pin. The pin supplies defaults for relevant work; it does not create a check requirement for an unrelated edit or override a mandatory repo gate.

```yaml
scope: rapid        # rapid | release
numerical: default  # default | affected
```

Both keys are optional. Resolve authority in the order `SKILL.md` rule 3 gives: an explicit task instruction, then standing owner and project instructions, then a valid pin, then the skill default (`rapid`, numerical classification by the change). A pin does not override a standing owner limit on breadth. A repository-mandated gate still applies unless its owner explicitly waives it. `release` means use the repo's release or delivery checks when this task is part of that activity; it is not a standing full-suite command for every doc edit. `numerical: affected` asks for numerical evidence when relevant values may change; it does not make a formatting edit change numerical results.

The schema is closed. On an unknown key or invalid field value, report that field and keep other valid settings. Resolve a consequential ambiguity before relying on the invalid field; do not silently downgrade it. If the YAML cannot be parsed, treat the pin as unresolved and seek the task or repository authority needed to choose checks. Do not invent a replacement file or policy.

When asked to change the pin, edit only the necessary keys and explain their intended scope. Do not create `.testing-policy.yml` as a routine byproduct of verification.
