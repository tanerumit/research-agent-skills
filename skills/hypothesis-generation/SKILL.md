---
name: hypothesis-generation
description: >
  Use when a defined phenomenon, observation, or preliminary finding needs
  competing explanations and discriminating predictions, or when planning a
  study to test those explanations. Trigger when asking why something was
  observed, building rival hypotheses, deciding what observation would tell
  them apart, or drafting a research-design brief or preregistration. Not for
  open-ended research ideation (`scientific-exploration`), evaluating an
  existing claim (`claim-evaluation`), formal literature reviews
  (`literature-review`), or executing analyses.
theme: research
version: v0.1.0
---

# Hypothesis generation

## Scope

Turn a defined phenomenon into testable candidate explanations and a feasible next test. The skill supplies the construction method; the commissioning role owns the research-design brief. A compact exercise does not require a full study protocol.

## Non-Goals

- Broader reframing or new research directions: `scientific-exploration`.
- Judging support for an existing claim, or the validity of a proposed protocol: `claim-evaluation`. Here, check only that candidates and tests are coherent.
- Evidence gaps and novelty checks: the `academic-researcher` role, with `zotero-research` for library evidence, `scholar-search` for a quick lookup outside it, and `literature-review` when a review is commissioned.
- Running the proposed test: the relevant analysis, modelling, or engineering owner. A design is not a result.
- Why a model or a piece of code produces an output: the `model-validator` role, or the language's discipline skill for a code defect.

These are handoffs to offer, not a chain to run and not authority to dispatch agents.

## Procedure

1. **Fix the observation and the question.**
   - Separate what was measured or reported from its interpretation.
   - Record the source, system, place and time, unit and scale, material uncertainty, and which results the analyst has already seen. For a theoretical phenomenon, state the premises; do not invent an observation.
   - Name the question and the intended claim: descriptive, associational, predictive, causal, or mechanistic.
2. **Bound the evidence.**
   - Reuse supplied and inspected evidence; note what each source supports, what could not be accessed, and the material gaps.
   - Search only where the task needs more, recording dates and coverage in proportion. A search that finds nothing does not show prior work is absent.
   - If missing evidence prevents a defensible formulation, stop or narrow the claim. Otherwise continue with the assumptions stated.
3. **Construct meaningful rivals.**
   - Keep the hypothesis, its mechanism, and its observable implications separate.
   - Consider distinct processes, measurement or processing artefacts, confounding, selection, reverse causation, chance variation, and differences of scale or context, where plausible.
   - Keep the ideas the owner supplied before adding to them. Do not force a fixed count or false symmetry; allow mixed mechanisms and an explanation nobody has considered.
4. **Derive discriminating predictions.**
   - For each candidate, state the conditions, the observable, the measurement, the expected pattern with justified uncertainty, and how at least one rival differs.
   - Name a result that would be incompatible with the candidate under the stated assumptions, and a result that would be indeterminate.
   - Check whether measurement resolution or natural variability could hide the difference.
   - If rivals predict the same observable, propose a different measurement or state that they cannot be told apart; `references/worked-examples.md` shows how.
   - Never invent an effect size to sound specific, and never treat an elaborate mechanism as evidence.
5. **Choose the smallest useful test.**
   - State the observation, comparison, experiment, or simulation that reduces the uncertainty, its feasibility, and the assumptions linking its result to the candidates.
   - Order tests by discriminating value, cost, and relevance to the decision. That order is a priority for investigation, not a ranking of which candidate is true.
   - For a causal target, define the contrast, outcome, target system, time horizon, estimand, and identification assumptions. Association or predictive accuracy alone cannot identify causation.
6. **Expand only for the requested deliverable.** For a research-design brief or preregistration, load `references/study-design.md`. For a narrow exercise, stop at the matrix and the next test.
7. **Preserve the discovery history and hand off.**
   - Label candidates derived from already-seen results as exploratory. A later plan cannot make the original observations prospective.
   - Where confirmation is intended, identify untouched data, new observations, or independent replication.
   - Pass on the open assumptions, the evidence needed, and the specific next action, without claiming confirmation or approval.

## Output

Default to the question, the observation and its evidence boundary, the matrix, and the next test:

| Candidate / mechanism | Conditions and assumptions | Observable / measurement | Expected pattern vs rival | Incompatible / indeterminate outcomes |
| --- | --- | --- | --- | --- |

Adapt the format to the caller; no separate report is required. Give source locators where a claim depends on evidence. A full design brief adds measurement and sampling, the proposed analysis and uncertainty, feasibility, and outstanding checks.

## Verification

- The candidates differ in substance, and the predictions actually distinguish them.
- The tests address the stated question at its scale.
- The limits on inference survive the handoff: a null result can mean weak information or a failed assumption, and surviving one test neither proves a candidate nor rules out unknown rivals.
- A dispute about validity goes to `claim-evaluation`.

## References

- Writing a requested study-design brief or preregistration plan: `references/study-design.md`
- Separating rivals that are hard to distinguish (step 4): `references/worked-examples.md`
- Checking upstream attribution or licence of the adapted methods: `NOTICE.md` and `LICENSE`
