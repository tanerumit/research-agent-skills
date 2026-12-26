---
name: scientific-exploration
description: >
  Use when opening a research space, generating unconventional directions, or
  connecting ideas across disciplines. Trigger when challenging framing
  assumptions, identifying research opportunities, or escaping a scientific
  creative block. Invoke for early exploration or reframing after surprising
  results. Not for turning an observation into testable explanations
  (`hypothesis-generation`), literature searching (`literature-review`),
  evaluating an existing claim (`claim-evaluation`), exploratory data analysis,
  or product scoping (`design-exploration`).
theme: research
version: v0.1.1
---

# Scientific exploration

## Scope

Open up and structure possible research directions before committing to a hypothesis or a study, or reopen a project after a surprising result or a changed constraint. The output is a short set of distinct, checked directions, each with a next step. The method applies to any field; one reference covers where openings arise in hydrology, climate adaptation, and decision making under uncertainty.

## Non-Goals

- An observation or defined phenomenon that needs rival explanations and tests: `hypothesis-generation`. Hand it the phenomenon, the candidate directions, where the evidence came from, and the open assumptions.
- Judging an existing claim, study, or protocol: `claim-evaluation`.
- A logged search or a review with a method: `literature-review`. This skill does only the quick prior-work lookup in step 5.
- Products, software, workflows, or capabilities: `design-exploration`.
- A dataset as the object of study: exploratory data analysis.

## Rules

1. **Generate before filtering.** Produce a varied set before applying feasibility, evidence, or resource filters. Filtering early suppresses the directions worth finding.
2. **Vary the transformation, not the wording.** Several directions that differ in mechanism, scale, method, or framing beat many variants of one idea.
3. **Classify each constraint.** Physical, ethical, and evidentiary constraints hold. Resource, institutional, and conventional constraints are open to question. Never relax an ethical or safety constraint as a creativity exercise.
4. **Label what is speculation.** Keep established knowledge, inference, analogy, and conjecture distinguishable. An analogy proposes a candidate; it does not show the candidate works.
5. **Novelty is proposed until checked.** An idea that seems original is not verified as new. State what was searched, and when.
6. **Rank directions to investigate, not explanations to believe.** A priority reflects what would be learned and at what cost, not the probability that an idea is true.

## Procedure

1. **Frame.** State the research object, what the exploration is for, the current understanding, the hard and provisional constraints, and what kind of novelty would be useful.
2. **Ground it.** Before generating, read what the owner already has on the topic: the Zotero library through `zotero-research`, the Brain wiki, and the current project's own material. List the assumptions the present framing rests on: conceptual, causal, methodological, measurement, scale, and institutional.
3. **Diverge.** Apply at least two different kinds of move. For a water, climate, or decision problem, work through `references/openings.md`; for general transformations, use `references/methods-and-triage.md`. Do not rank yet.
4. **Cluster and triage.** Group the ideas, name hybrids and tensions, and label each direction with the portfolio labels in `references/methods-and-triage.md`. Keep one or two high-upside directions that are currently blocked, with the blocker named.
5. **Check prior work, briefly.** For each shortlisted direction, run a bounded lookup with `scholar-search`: a few queries, the top results, and any recent review. Record the terms, the date, and what was found. Finding nothing in a bounded lookup does not establish that the idea is new.
6. **Hand off.** Write a candidate card per shortlisted direction and name the next capability.

## Verification

- The set contains different mechanisms, framings, scales, or methods, not paraphrases.
- Each shortlisted direction states its proposed novelty and how it was checked, its key assumption, the evidence it needs, and a next step more specific than "do more research".
- Speculation is labelled, and hard constraints were respected.
- The report says whether the requested breadth was reached and what remains unchecked.

## Output

An exploration map: the framing, the assumptions challenged, the idea clusters, the candidate cards for shortlisted directions, the parked directions with their blockers, and the open questions.

## References

- Looking for openings in hydrology, climate adaptation, or decision making under uncertainty (step 3): `references/openings.md`
- Transforming ideas in any field, or labelling, recording and routing candidates (steps 3 and 4): `references/methods-and-triage.md`
- Checking provenance or licence of the adapted concepts: `NOTICE.md` and `LICENSE`
