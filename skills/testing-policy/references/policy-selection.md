# Policy selection

Load when the rapid/release or numerical classification is genuinely ambiguous. These examples illustrate decisions, not a fixed number of tests or commands.

- Local CLI message: rapid, numerical unaffected; inspect or invoke the affected command if needed.
- Missing-data NaN bug: rapid unless wider impact emerges, numerical affected; show red/green if feasible and check a relevant downstream calculation.
- Public helper rename: follow actual consumers and repo contract; check affected imports and unchanged consumers. Public visibility alone is not a release trigger.
- Monthly to seasonal aggregation: numerical affected; check an independently expected seasonal value and any affected figure or consumer.
- Figure recolor: numerical unaffected; render and inspect if visual output matters.
- Compute dependency bump: numerical potentially affected; check a representative result and compatibility. A test-only dependency bump usually affects the test/runtime contract instead.
- Deliverable preparation: follow actual delivery and repo requirements; check the delivered artifact and material claims.

An unchanged file can be a consumer of a changed contract. Conversely, touching a public symbol, notebook, or shared output does not automatically require a full suite. The relevant question is which behavior and consumers the change can affect, and which delivery checks are actually declared.

For scientific figures, distinguish presentation from changed data or aggregation. When previously changed results are now being shared, examine the accumulated unverified numerical claims, even if the current diff is only a label. A green software suite alone does not establish scientific validity.
