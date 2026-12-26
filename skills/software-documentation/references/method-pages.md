# Method pages

Load when explaining how a method works and when it can be trusted: a method page, a technical note on a maintained tool, or a scientific explanation inside a guide or README. For a scientific README, apply these rules only to the scientific claims it actually makes, and link to deeper pages.

## Procedure

1. **Lead with the question.** Open with the scientific question, the interpretation, or the action. Introduce software mechanics when the reader needs them. Use the domain's familiar terms and explain local meanings.
2. **Reconcile three sources of evidence.**
   - Literature, for the scientific rationale. Read what the cited source actually supports, not only its metadata.
   - Source code, tests, and schemas, for what the software does.
   - Attributable evaluations, for where it applies.

   What upstream software can do does not establish what is enabled or how it performs locally. Link upstream documentation for upstream contracts, and explain local choices and departures. Flag a discrepancy; writing the page does not authorize changing the method or promoting incidental behaviour to a guarantee.
3. **Explain at the depth the reader needs.** Cover the question and intended use, the mathematical definitions with units, the implemented algorithm and its approximations, the choices a user can make, an interpretable example, the assumptions, and the limitations. Define symbols and the temporal and spatial aggregation conventions that affect meaning. Link to parameter and output reference; do not reproduce complete schemas.
4. **Bound the claims.** State the variables, periods, locations, regimes, and input domain the evidence covers. Keep four things apart: the code runs, the result is physically plausible, the method has empirical skill, and the result is adequate for a decision. A missing evaluation narrows the claim. It does not justify an invented confidence interval, or words such as "validated" and "robust".
5. **Make examples attributable.** State the data access, environment, compute cost, configuration, software version, and where the output came from. Say whether an example is computed on render or shows retained results. Explain the expected output and the common recovery paths. Use existing run records; `scientific-workflows` owns the design or repair of example execution.
6. **Connect figures and text.** Give each figure a question, units, readable labels, a caption, and alternative text. Define uncertainty and reference conditions where they change the meaning. Provide a static explanation for essential interactive content. `data-visualization` owns quantitative design, and `diagram-design` explanatory diagrams.

## What each claim needs

| Claim | Evidence |
|---|---|
| The method has a stated rationale | The primary source, including its qualifications |
| The software implements a behaviour | The supported version's contract, source, and affected tests |
| An example produces a result | An attributable execution, or retained output identified as such |
| A result is adequate for a use | An evaluation covering that use and its stated limits |

Rendering proves presentation, not numerical reproduction. Inspect execution settings before a render that could fetch data or run a simulation.
