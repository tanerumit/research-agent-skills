# Method specifications

Specify a scientific or computational method in enough detail for another team to reproduce, critique, or replace it. Apply the common contract and placement rules in `../SKILL.md`; use the following content without forcing exact headings where the repository has a suitable format.

## Method contract

- **Context and scope:** the problem, current gap, intended use, and boundaries with neighboring methods.
- **Assumptions:** distinguish structural/stationarity, data, and operational assumptions where relevant. Explain which most affect results and how their violation would be detected or affect interpretation.
- **Inputs and provenance:** identify source/DOI/dataset version, spatial and temporal coverage, units and conventions, preprocessing, and material access or licensing constraints. Label unknowns rather than inventing sources.
- **Method:** give ordered operations, equations, and conditional or iterative logic. Define notation and units consistently and cite the underlying method. Use pseudocode or a diagram when it resolves ambiguity; link implementation instead of substituting code for the mathematical or procedural contract.
- **Parameters and defaults:** name/symbol, value or selection rule, admissible range, justification, and which parameters are fixed or tuned. Record seeds, software versions, and other execution conditions when necessary to reproduce results.
- **Validation:** specify baseline/comparator, metrics, justified acceptance criteria, holdout or cross-validation design where applicable, diagnostics, and recognizable passing and failing outcomes. Distinguish validation still planned from evidence already obtained; do not invent thresholds to fill a template.
- **Uncertainty:** describe propagation, reporting, and bounds. Distinguish variability and knowledge uncertainty where consequential; state important sources left unquantified and why.
- **Alternatives, limitations, and revision triggers:** explain credible options, the conditions favoring each, unresolved questions, and evidence that would overturn the selected method.
- **References:** retain citations for theory, data, and related specifications or decisions; link authoritative contracts rather than copying them.

## Completion check

Check equations, parameter definitions, dimensions, temporal/spatial conventions, and algorithm steps for internal consistency. A qualified reader should be able to reconstruct the method from the specification and its explicitly linked inputs/contracts. Identify missing information that prevents this.

A method without a validation regime is incomplete. Trace validation to the claims and intended use, including material failure modes and uncertainty. Document what domain evaluation remains necessary; writing or agreeing to the specification does not establish scientific validity.
