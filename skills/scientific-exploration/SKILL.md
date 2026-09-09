---
name: scientific-exploration
description: >
  Use when opening a research space, generating unconventional directions, or
  connecting ideas across disciplines. Trigger when challenging framing
  assumptions, identifying research opportunities, or escaping a scientific
  creative block. Invoke for early-stage exploration before observations or
  data support a specific hypothesis. Not for literature searching,
  exploratory data analysis, product scoping, or evaluating an existing claim.
theme: research
version: v0.1.0
---

# Scientific exploration

## Scope

Expand and structure possible research directions before committing to a
specific hypothesis or study. This skill supports divergent scientific
reasoning, cross-domain connection-making, assumption reversal, and early
methodological imagination while keeping speculation visibly separate from
established evidence.

**Role/skill boundary:** this skill supplies reusable ideation methods. A
researcher role owns a bounded literature map, proposal direction, or other
research deliverable that may use those methods.

## Non-Goals

- Use `hypothesis-generation` when observations, preliminary data, or a defined
  phenomenon must become testable mechanisms and predictions.
- Use `claim-evaluation` when an existing claim, study, protocol, or evidence
  base needs critical evaluation.
- Use a literature-review capability when the task requires finding or mapping
  current scholarship rather than generating possibilities.
- Use `design-scoping` for products, software, workflows, or capabilities rather
  than scientific questions.
- Use exploratory data-analysis methods when the primary object is a dataset.

## Operating Rules

- Separate divergence from evaluation. Generate a varied option set before
  applying feasibility, evidence, or resource filters.
- Label analogies, conjectures, and speculative mechanisms explicitly; creative
  usefulness does not make them established facts.
- Vary the transformation, not merely the wording: reverse assumptions, shift
  scale, change constraints, import mechanisms, or recombine dimensions.
- Preserve the researcher's constraints and domain knowledge while questioning
  whether each constraint is physical, ethical, evidentiary, or conventional.
- Prefer several meaningfully different directions over many cosmetic variants
  of one idea.
- Record provenance when an idea depends on a known method, theory, dataset, or
  result. Mark items that require literature verification.
- Apply only a light triage at the end. Detailed validity, bias, statistics, and
  evidence assessment belong to `claim-evaluation`.

## Workflow

1. **Frame the exploration.** State the research object, intended use, current
   understanding, hard constraints, provisional constraints, and what kinds of
   novelty would be useful.
2. **Expose assumptions.** List the conceptual, causal, methodological,
   measurement, scale, and institutional assumptions shaping the current
   framing.
3. **Diverge deliberately.** Apply two or more distinct transformations from
   `references/ideation-methods.md`; generate options without ranking them.
4. **Connect and cluster.** Group ideas by mechanism, scale, method, target,
   or theoretical implication. Name combinations and tensions that were not
   visible in the original framing.
5. **Run light triage.** Use `references/idea-triage.md` to distinguish promising,
   provocative, blocked, and verification-dependent directions without turning
   the session into a full appraisal.
6. **Choose the handoff.** Send observation-backed candidates to
   `hypothesis-generation`, critique-ready candidates to `claim-evaluation`,
   and evidence gaps to the appropriate research or literature capability.

## Verification

- Verify that the option set contains genuinely different mechanisms,
  framings, scales, or methods rather than paraphrases.
- Check that established knowledge, inference, analogy, and speculation are
  distinguishable.
- Confirm that each shortlisted direction states its novelty, key assumption,
  evidence need, and smallest useful next step.
- Report whether the exploration achieved the requested breadth and constraints;
  state any residual risk from unchecked assumptions or unverified analogies.
- Revise when evaluation was applied so early that it suppressed divergence, or
  when unconstrained novelty ignored hard ethical or physical limits.
- Use `skill-maintenance` for verification review after meaningful trigger,
  boundary, or behavior changes; use `brain-agent-system` for activation and
  vendoring changes.

## Output

Provide an exploration map containing the framing, challenged assumptions,
idea clusters, shortlisted directions, unresolved questions, evidence to seek,
and the next capability or experiment each direction requires.

## References

- `references/ideation-methods.md` — load when choosing or combining divergent
  transformations such as analogy, reversal, scale shifts, morphological
  exploration, SCAMPER, contradiction analysis, or backcasting.
- `references/idea-triage.md` — load after divergence to cluster options, apply
  light filters, preserve high-upside uncertainty, and route next steps.
- `NOTICE.md` and `LICENSE` — provenance and MIT license for adapted upstream
  concepts.
