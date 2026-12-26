---
name: claim-evaluation
description: >
  Use when evaluating a scientific claim, stress-testing a study or protocol,
  or checking whether evidence supports a conclusion. Trigger when identifying
  bias, confounding, validity threats, statistical overreach, or alternative
  explanations. Invoke when weighing mixed evidence or calibrating confidence
  across studies. Not for open-ended ideation, formal peer-review reports,
  review protocols and evidence records (`literature-review`), or statistical
  implementation alone.
theme: research
version: v0.2.2
---

# Claim evaluation

## Scope

Judge how well evidence supports a scientific claim: in a manuscript, proposal, protocol, synthesis, technical argument, or research decision. The skill supplies the method; the consuming role owns the critique, verdict, or deliverable. The core applies in any discipline, and one reference covers the claims common in hydrology, climate impacts, and decision analysis.

## Non-Goals

- Divergent research directions and early possibilities: `scientific-exploration`.
- Building competing hypotheses, predictions, and tests: `hypothesis-generation`. This skill appraises support for a claim that already exists.
- A formal manuscript review with a recommendation: the `academic-reviewer` role.
- Search, screening, and evidence records for a review: `literature-review`.
- Running an analysis or a model: the relevant statistical or modelling skill. This skill judges whether the inference is warranted.

## Rules

1. **Start from the exact claim.** State what must be true for the conclusion to hold before applying any checklist.
2. **Tie every concern to something.** Each one names the evidence, the missing detail, the inference step, or the plausible alternative it rests on.
3. **Rank by effect on the main conclusion.** Lead with what could change it. Keep the strengths and the convergent evidence that survive scrutiny.
4. **A reporting gap is uncertainty, not a flaw.** Separate what the design cannot do, what was done badly, and what was not reported.
5. **Use standards that fit the field and the claim.** Clinical evidence hierarchies and their grading tools are domain tools, not universal rankings.
6. **Keep significance, magnitude, relevance, and generality apart.**
7. **Say what would change the assessment.**

## Procedure

Appraise only the dimensions the claim depends on. A non-statistical argument needs no statistical appraisal, and a single study needs no cross-study weighing.

1. **Frame.** Identify the claim, the decision it feeds, the target system or population, and how strong a conclusion is being asserted.
2. **Map the claim.** Separate observation, derived result, interpretation, causal claim, generalization, and recommendation. Compare the strength of the language with the evidence.
3. **Appraise the load-bearing steps.** Design and measurement, bias and confounding, and statistical inference, as relevant. Load `references/appraisal.md`. For a trend, attribution, projection, model-performance, or robustness claim about a water or climate system, also load `references/water-climate-claims.md`.
4. **Test alternatives.** Name the competing explanations that are plausible, and the observation or analysis that would discriminate among them.
5. **State confidence.** Use the shared scale in `references/confidence-and-handoff.md`, and load it when weighing several studies or passing a finding to another role.
6. **Deliver in proportion.** Separate what threatens the conclusion, what limits its interpretation, and what is minor. State the conclusion that remains supported.

## Verification

- Every major concern names the affected claim, its basis, and its consequence for the inference.
- Alternatives are plausible and discriminating, not objections added for balance.
- Strengths, limits, and confidence wording follow the evidence, not a preferred conclusion.
- Checklist coverage has not replaced ranking, and no reporting gap is presented as a proven flaw.

## Output

Use the consuming role's format. Give the claim, the conclusion the evidence supports, the material concerns, and the confidence with its reasons. Do not impose a full appraisal report on a bounded critique.

## References

- Mapping a claim, or appraising its design, causal reasoning, bias, statistics, or qualitative evidence: `references/appraisal.md`
- Judging a trend, attribution, projection, model-performance, or robustness claim about a water or climate system: `references/water-climate-claims.md`
- Stating confidence, weighing several studies, transferring a finding to a new setting, or handing it on: `references/confidence-and-handoff.md`
- Tracing a source cited in the other references: `references/bibliography.md`
- Checking provenance or licence of the adapted concepts: `NOTICE.md` and `LICENSE`
