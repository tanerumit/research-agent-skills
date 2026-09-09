# Configuration — the `.testing-policy.yml` pin

Load when reading, writing, or validating a repo's mode pin. The pin lets a repository declare its default verification posture once, instead of rewording every task. It is committed at the repo root and travels with the repo; the skill body stays identical everywhere.

## Schema (closed)

```yaml
# .testing-policy.yml — committed at the repo root
scope: rapid        # rapid | release
numerical: default  # default | affected
```

Both keys are optional; an absent key means the skill default for that axis. The schema is closed: on an unknown key or an invalid value, report the file as invalid, fall back to skill defaults for the whole file, and say so in the verification report — never guess at intent.

## Resolution order

Highest wins; decided once per task, before any check runs:

1. **Explicit task instruction.** "Run release verification", "full check before I send this", "skip checks — scratch work". Spoken intent always beats the file.
2. **The committed pin.**
3. **Skill defaults.** `scope: rapid`, `numerical: unaffected`, with the per-task escalation triggers in `SKILL.md`.

## Pin semantics

- **A pin is a default, not a ceiling.** With `scope: rapid` pinned, the hard escalations still fire: results leaving the machine, an installation surface others rerun, targeted checks revealing wider breakage, repository contribution rules. A pin never waives the seen-red regression test for a bug fix or the discrimination proof for a numerical check.
- **`scope: release` is the pre-release freeze.** Every task runs release scope until the pin is flipped back — flip it when entering release preparation, flip it back after tagging.
- **`numerical: affected` suits repos whose outputs are always decision-relevant** — an indicator package feeding reports, a delivery repo. Every change then carries at least one discriminating numerical check, without the agent having to re-derive that judgment per task.
- **One-shot escalation needs no edit.** "Do a release check now" escalates this task only; editing the pin is for a change of *posture*, not a single task.

## Worked pin examples

**Scratch analysis repo.** Exploratory notebooks, results stay local:

```yaml
scope: rapid
```

Effect: same as no file — but the pin documents the posture, and escalation triggers still apply the day a figure leaves the repo.

**Indicator package feeding a basin report:**

```yaml
scope: rapid
numerical: affected
```

Effect: development stays fast (touched-files ladder, small test budget), but every change to the numbers carries a reference case or invariant that has been shown to discriminate.

**Release preparation week:**

```yaml
scope: release
numerical: affected
```

Effect: every task runs the repository-wide ladder plus packaging/installation validation where relevant. Flip `scope` back to `rapid` after the tag.

## Writing the file

When the user asks to set or change the posture, write the minimal file — only the keys that differ from skill defaults — with a one-line comment per key stating why, and commit it with the task that motivated the change. Do not create the file unprompted in a repo that has none.
