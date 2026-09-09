# Reciprocity of deference

Load this before closeout when two skills touch the same decision. `SKILL.md`
carries the invariant; this file carries the reasoning and the forensics.

## Why one-directional boundaries do not bind

Stating a boundary in only one direction does not bind. The skill that yields
authority declares the handoff in its Non-Goals, but the skill that *holds* the
authority is the one loaded at the moment of the decision, and if its body
never names the yielding skill, the agent acting on it has no reason to look.

The asymmetry is invisible on inspection — each file reads correctly on its own
— and it surfaces only as behavior that ignores the policy the portfolio
thought it had.

## Forensics: the 2026-08-11 testing-policy review

That review traced four separate cases to this one pattern:

- `python-discipline` and `r-discipline` each said "Run for every change" while
  `testing-policy` capped the same ladder at the touched files, and neither
  named `testing-policy`.
- `bug-diagnosis` was deferred to by `testing-policy` but named five siblings
  back, not it.
- `r-discipline` summarized testthat craft without naming
  `testing-r-packages`.

In each case an uncapped rule beat a budget that existed but was never pointed
at, and the retired `test-driven-development` won its conflict the same way.

## Vendored skills are exempt

Reciprocity is enforceable only between owned skills: a vendored body must stay
byte-identical to upstream. When an owned skill defers to a vendored one, carry
the pointer on the owned side alone and treat the missing return reference as
expected rather than a finding.
