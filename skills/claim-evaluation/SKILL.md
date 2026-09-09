---
name: claim-evaluation
description: >
  Use when evaluating a scientific claim, stress-testing a study or protocol,
  or checking whether evidence supports a conclusion. Trigger when identifying
  bias, confounding, validity threats, statistical overreach, or alternative
  explanations. Invoke when weighing mixed evidence or calibrating confidence
  across studies. Not for open-ended ideation, formal peer-review reports,
  systematic-review protocols, or statistical implementation alone.
theme: research
version: v0.2.1
---

# Claim evaluation

## Scope

Evaluate the strength of scientific claims by tracing them to study design,
measurement, analysis, evidence quality, and inference. This skill supplies
reusable appraisal methods for manuscripts, proposals, protocols, syntheses,
technical arguments, and research decisions across disciplines.

**Role/skill boundary:** this skill provides the evaluative framework. The
`critical-thinker`, `academic-reviewer`, `wiki-author`, or another consuming
role owns the bounded critique, review verdict, synthesis, or decision-facing
deliverable.

**Calling contexts:** `design-review-loop` § stage 1b binds this skill as the
scientific and methodological soundness lens on the design under review.

## Non-Goals

- Use `scientific-exploration` for divergent research directions, analogies,
  and early-stage possibility generation.
- Use `hypothesis-generation` to turn observations or data into competing
  mechanisms, predictions, and tests.
- Use `academic-reviewer` when the deliverable is a formal manuscript review
  with major/minor concerns and a recommendation.
- Use `systematic-reviewer` when the task requires a reproducible search,
  screening, extraction, and risk-of-bias protocol.
- Use the relevant statistical, modeling, or validation capability to execute
  analyses; this skill evaluates whether the inference is warranted.

## Operating Rules

- Start from the exact claim and intended inference. Do not apply a generic
  checklist before identifying what must be true for the conclusion to hold.
- Trace every concern to evidence, a missing detail, an inference step, or a
  plausible alternative explanation.
- Match the framework to the discipline and claim. Treat GRADE and clinical
  evidence hierarchies as domain-specific tools, not universal rankings.
- Distinguish design limitations from execution failures and reporting gaps.
  Missing information creates uncertainty; it does not prove poor practice.
- Separate statistical significance, effect magnitude, practical relevance,
  and confidence in generalization.
- Rank concerns by their effect on the main conclusion. Preserve strengths and
  convergent evidence that survive scrutiny.
- Calibrate language to evidence strength and state what additional information
  would change the assessment.

## Workflow

1. **Frame the appraisal.** Identify the object, decision context, domain,
   target population or system, and the strength of conclusion being claimed.
2. **Build a claim map.** Separate observations, analyses, interpretations,
   causal claims, generalizations, and recommendations. Load
   `references/claim-and-inference.md`.
3. **Assess design and measurement.** Test whether the design can answer the
   question and whether measures represent the intended constructs. Load
   `references/study-design.md`.
4. **Identify bias and confounding.** Examine selection, measurement,
   performance, attrition, analysis, reporting, and researcher degrees of
   freedom. Load `references/bias-and-confounding.md`.
5. **Assess statistical inference.** Check estimands, sample information,
   assumptions, multiplicity, uncertainty, missingness, model validation, and
   interpretation. Load `references/statistical-appraisal.md`.
6. **Weigh the evidence.** Evaluate relevance, consistency, independence,
   directness, precision, transparency, and convergence using a domain-fit
   framework. Load `references/evidence-synthesis.md`.
7. **Test alternatives.** Name plausible competing explanations, identify what
   evidence discriminates among them, and state which concerns materially
   weaken the conclusion.
8. **Deliver a proportionate assessment.** Separate conclusion-threatening,
   interpretation-limiting, and minor issues; state supported conclusions and
   unresolved uncertainty.

## Verification

- Verify that every major concern identifies the affected claim, supporting
  evidence or missing information, and consequence for inference.
- Check that the appraisal uses standards appropriate to the study type,
  discipline, and decision context.
- Confirm that alternative explanations are plausible and discriminating, not
  speculative objections added for symmetry.
- Verify that strengths, limitations, and confidence language agree with the
  evidence rather than the assessor's preferred conclusion.
- Revise when checklist coverage substitutes for prioritization or when a
  reporting omission is treated as proof of methodological failure.
- Use `skill-maintenance` for verification review after meaningful trigger,
  boundary, or behavior changes; use `brain-agent-system` for activation and
  vendoring changes.

## Output

Provide the claim under appraisal, evidence map, strengths, ranked concerns,
alternative explanations, supported conclusion, confidence level, information
needed to resolve uncertainty, and any framework-specific assessment requested
by the consuming role.

## References

- `references/claim-and-inference.md` — load for claim decomposition, causal
  reasoning, alternative explanations, logical errors, and confidence language.
- `references/study-design.md` — load for research-question fit, validity,
  measurement, controls, sampling, transparency, and protocol appraisal.
- `references/bias-and-confounding.md` — load for bias pathways, confounding,
  selective reporting, researcher degrees of freedom, and mitigation evidence.
- `references/statistical-appraisal.md` — load for estimands, power,
  assumptions, multiplicity, uncertainty, missing data, modeling, and
  interpretation.
- `references/evidence-synthesis.md` — load when weighing multiple studies,
  applying evidence-grading frameworks, resolving inconsistency, or
  communicating confidence.
- `NOTICE.md` and `LICENSE` — provenance and MIT license for adapted upstream
  concepts.
