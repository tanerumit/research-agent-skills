---
name: testing-policy
description: >
  Use when deciding how much verification a code, data, figure, dependency,
  or notebook change needs. Trigger when choosing targeted versus broad
  checks, assessing a numerical difference, planning a required delivery
  gate, handling a slow suite, or reading a `.testing-policy.yml` pin.
  Not for test implementation (`python-discipline`, `r-discipline`), bug
  diagnosis, or scientific fingerprint management (`scientific-workflows`).
theme: workflows
version: v0.8.0
---

# Testing Policy

## Scope

Select sufficient evidence for the actual change and stop when that evidence is sound. Keep software behavior and numerical meaning as separate questions. The repository, user, and delivery contract own required gates; this skill chooses proportionate additional checks. `task-brief` records the chosen checks for a handoff; this skill selects them.

## Non-Goals

- Use `git-workflow` for commit and integration mechanics; this skill selects relevant checks and evidence reuse without waiving required Git gates.
- Use `python-discipline` or `r-discipline` for test craft, commands, and diagnosing a reported defect.
- Use `scientific-workflows` for baseline/fingerprint management and `hydrologic-modeling` for domain plausibility.
- Use `scientific-workflows` for environment locks and portability; `robustness-metrics` for metric choice and interpretation.
- Do not maximize test count, coverage, or tools run. Do not create a suite merely because a repository lacks one.

## Operating Rules

1. **Start with the change and its consumers.** Inspect the actual affected behavior, relevant unchanged callers or downstream consumers, and the project's documented checks. Inspection alone can suffice for a reversible prose or configuration clarification. Choose the smallest checks that could reveal a plausible error; do not impose a one-command quota or restrict checks to touched files.
2. **Separate breadth from numerical meaning.** Go beyond targeted checks only on one of three grounds: a declared repository or delivery gate, an identified affected consumer or observed failure that targeted checks cannot cover, or an owner decision. Use `release` when a ground applies and `rapid` otherwise. When wider impact is only uncertain, narrow it by inspection or a targeted check, then ask before any broader suite. A public symbol, notebook caller, or shared output does not alone require a full suite. This is the only broadening rule; later rules refer to it. Mark numerical claims `affected` when an equation, input, transformation, dependency, or plotted values could change scientific meaning. This axis calls for a discriminating numerical check, not automatically every software tool. Load `references/policy-selection.md` only for ambiguous combinations.
3. **Honor actual authority.** Resolve an explicit task instruction first, then standing owner and project instructions, then the relevant repository pin, then skill defaults. Follow mandatory repo or delivery gates unless the owner explicitly waives them. A standing preference that limits breadth, such as full suites only on request, waives no mandatory gate but does bind discretionary choices: when the evidence points to a broader run than it allows, report the risk and ask instead of running it. Apply a pin only to work it governs; a documentation edit does not inherit a costly code gate merely because a release posture is pinned. Load `references/configuration.md` when a pin matters or its config is invalid. Before broad work under a gate that tolerates no failures beyond a recorded baseline, confirm the baseline is current with the repository's baseline check or one full run, costed under rule 8. Failures it finds predate the work: report them and fix or re-record them with the owner, so they do not surface later as a blocked commit that happens to touch their tests.
4. **Make checks discriminate.** For a bug fix, show the defect failing on unfixed behavior and passing after repair where feasible; state when pre-fix proof is unavailable. Other tests need a meaningful expected outcome, not a ritual first red run. Reuse existing validated evidence while inputs, candidate, environment, and claim remain relevant. Avoid tautological expectations and tests of incidental implementation order. Retain a test only for meaningful behaviour that needs ongoing protection: future value decides, not occurrence count. Prefer strengthening existing coverage, keep one-time diagnostics temporary, and remove a test whose purpose has gone while preserving coverage of current contracts.
5. **Verify numerical claims independently.** When numerical meaning is affected, use an analytical case, independent result, physical invariant, benchmark, or other check that could fail on a plausible wrong answer. Choose by the claim, not a universal ranking. State justified tolerances and explain observed differences, including unexpected small regressions. Load `references/scientific-checks.md` for this branch: testing whether a new check discriminates, deriving tolerances, and seeded or stochastic results.
6. **Trust completed, attributable execution.** For detached checks, establish candidate, checkout, process completion, exit, and log attribution before reporting a result. Reuse established runtime evidence while it still applies. Load `references/execution-checks.md` for an unfamiliar or changed runtime contract, a borrowed environment, or detached or ambiguous output.
7. **Select follow-up gates from the unverified delta.** A preceding broad change does not automatically escalate a subsequent narrow change. Review all intervening changes and affected consumers; rerun checks for invalidated claims and retain evidence for unchanged claims. Classify behavior, not the directory: console wording alone differs from exit-status or parsed-output changes. Escalate a follow-up only on rule 2's grounds; mandatory fresh release gates remain fresh. Load `references/suite-cost.md` for selective reuse and how to record it.
8. **Bound verification before running it.** State the changed claims, selected checks, completion criterion and cumulative wall-time budget in the existing plan or a brief update. A change settled by inspection or one quick check under rule 1 needs no stated bound. Routine changes default to **10 minutes** unless the owner agrees otherwise; diagnosis, repairs, reruns and required hooks all count. Estimate expensive mandatory gates before launching them. If they will exceed the budget, obtain an explicit cost/scope decision first; a budget never silently waives a required gate. At the limit, stop at a safe boundary and report; `references/suite-cost.md` § Verification budget gives the procedure.
9. **Stop when evidence is sufficient.** Run required gates and enough targeted checks to support the change. Repeat when changed implementation, dependencies, inputs, environment or failed checks undermine the relevant claim. Report retained evidence separately from fresh execution: selective reuse is not a full-suite pass on the new candidate. A shared task ID is not evidence. Do not recite unused axes or omitted tools as a ritual.

## Workflow

Plan implementation, mandatory hook, integration and push checks as one sequence. Count hook execution toward verification: when it supplies the required check at the right point, avoid a duplicate manual run unless an earlier result is needed to guide a repair or resolve a specific risk. Keep required hooks enabled. An explicit fresh gate remains binding; do not add another run merely because the work reaches commit, merge or push. Reuse attributable results through the rules above rather than creating a new evidence system for an ordinary task.

Inspect the change, consumers, project pin and mandatory gates, then choose the breadth and numerical branch. State the bound rule 8 requires when the plan goes beyond a quick check, then run the narrowest sufficient check first. When a change promises to read, resume or reuse previously saved artifacts, check representative pre-change artifacts before costly fresh-run tests; fresh output does not establish backward compatibility. Load `references/execution-checks.md` § Saved-artifact compatibility.

Broaden only on rule 2's grounds. If the required suite is slow, load `references/suite-cost.md` for measured options and any documented selection/closure policy. Stop when the required gates and relevant claims have evidence.

## Verification

- Check that selected tests can catch a plausible defect in the changed behavior or affected unchanged consumer.
- For consequential numerical changes, check expectation independence, discrimination, tolerance, and materiality.
- Check mandatory gates, process exit, candidate identity, and exact results before claiming completion; state unresolved limits plainly.

## Output

Report the checks run, their observed results, any material scientific difference, and the remaining limitation that matters to the decision.

## References

- Settling an ambiguous breadth or numerical-meaning decision: `references/policy-selection.md`
- Applying a repository pin, or handling an invalid one: `references/configuration.md`
- Checking a change that affects numerical meaning: `references/scientific-checks.md`
- Handling a required suite that is too slow, reusing evidence, proposing test selection, or reaching the verification budget: `references/suite-cost.md`
- Working with a borrowed environment, an unfamiliar runtime contract, detached or ambiguous check output, or saved-artifact compatibility: `references/execution-checks.md`
