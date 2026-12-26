# Slow suites and selection

Load when a required suite is too slow for its gate, or someone proposes a targeted subset instead. The repository owns the gate; this reference helps make a justified selection or cost decision.

First identify the declared gate and the claim it protects. If a subset is permitted, include affected consumers even when their files did not change. Import or filename maps can miss source scanners, generated-contract tests, configuration readers, and integration paths. State what the selection covers, what it could miss, and where any omitted gate is expected to run. Do not claim that a targeted green run is equivalent to an unrun required suite.

Measure timing when suite optimization is needed or requested. Use the project's documented runner and representative conditions; avoid optimizing from an anecdote or an average that hides a slow tail. Depending on the evidence, reduce unnecessary setup/render/subprocess cost, parallelize where tests are independent, introduce useful tiers, or improve selection. Parallelism can expose shared fixtures, locks, databases, and filesystem state, so check those constraints before enabling it. There is no mandatory order among these options and no automatic full-suite run before every merge.

For a long pytest run, include `--durations=10` and stream progress so slow cases and completion are observable. Check available resources before running several heavy suites concurrently; on a saturated machine, serialize them or use bounded workers when fixture independence permits. Leave unrelated jobs alone. With Conda, `conda run --no-capture-output -n <environment> ...` streams child output. Investigate measured slow setup and subprocess costs before adding parallelism or a result cache. Report a timeout and any discriminating rerun separately; a passing rerun does not make the original failure disappear.

## Reuse after a follow-up change

An equivalent candidate can reuse passing evidence with unchanged relevant dependencies and inputs. For a different candidate, review the complete delta since the applicable verified revision, including test readers and transitive consumers. State which claims changed, which remain valid, and which new checks cover the changed claims. Bind the review to the tested revisions and exact diff; later edits require an updated review and affected checks. Repeated follow-ups must account for the cumulative delta or use a project-supported evidence chain that validates every transition.

For example, after a broad runtime change passes full and end-to-end gates, a console wording edit needs the ordinary local gate and affected console checks when control flow and parsed output remain unchanged. Retain the earlier workflow evidence with that rationale. A changed exit code, dependency, input, or uncertain consumer invalidates the corresponding claims and can require broader execution.

Use the project's evidence mechanism; a path allowlist or successful focused command alone does not establish adequate coverage. Preserve failed/skipped-check refusals and evidence integrity. Report earlier retained claims separately from checks executed on the new candidate. This policy does not turn an earlier full-suite result into a full-suite pass on the new tree, or waive fresh release gates.

## Verification budget

The budget `SKILL.md` rule 8 sets is cumulative wall time. It includes diagnosis, environment and test repairs, reruns and required hooks; changing commands or agents does not reset it. Pause before expanding into unrelated defects or broader suites.

At the limit, stop at a safe boundary and preserve evidence. Report completed checks, unverified claims, and the smallest next check with its estimated cost. Then wait for approval of a bounded extension, a narrower acceptance, or deferral; elapsed time and an earlier approval are not an extension.

Record a follow-up review's candidate identities, impact rationale, retained claims and new checks with the project's evidence mechanism.
