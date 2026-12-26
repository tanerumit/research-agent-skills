# Research fan-out

Load when an authorized multi-agent task spreads one research question across parallel researchers. Rule 1 still governs: fan-out beyond the host's worker allowance needs explicit multi-agent authority. Without it, research inline or within that allowance, using the same lane brief and notes contract.

## Decompose

- Ask about ambiguity only when it would change the search: terminology, jurisdiction or basin, entity identity, period, or scenario.
- Split the question into mutually exclusive, collectively exhaustive lanes. Add a second lane on one facet only when an independent perspective (discipline, method, stakeholder) could change the answer.
- Size by structure: one lane for a single factual question, about three for a focused topic, one per criterion for a comparison, one per entity or region for an enumeration. Each lane must pass Rule 2's gate; do not add lanes to fill a plan.
- Route scholarly lanes to `academic-researcher` and version-specific technical lanes to `technical-researcher`. A formal review protocol is one `academic-researcher` assignment, not a fan-out.
- When extending earlier research, fan out only what is new or must be rechecked.

## Lane brief

Each brief, beyond Rule 7's handoff, states: the narrow topic and objective; two to five key questions; source priorities (library and Brain sources first, then primary over aggregator); every constraint copied from the request (period, region, scenario, version); the absolute notes path; and the stop rule: stop when the questions are answered, searches stop yielding new material, or about fifteen search and fetch calls are spent. Ask for short, varied queries and full-source reading rather than snippets.

## Lane notes contract

One notes file per lane, with these parts for each key question:

- **Takeaway** — one or two sentences.
- **Cited findings** — each with a source locator; record conflict inline as "finding — [A]; contradicted by [B]".
- **Inferences** — the researcher's own reasoning, labelled as such.
- **Gaps** — unanswered questions and why. "No reliable source located in this search" is a finding.

Nothing unsourced appears outside Gaps. Speculative or forecast claims are marked as such.

## Gap round and synthesis

1. Read each lane's return summary, not its full notes, to keep the coordinator's context clean.
2. Run at most one gap-closing round, only for gaps that would make the answer misleading; then synthesize regardless of what it returns.
3. Use one synthesizer: the coordinator inline, or one writer counted under Rule 1. It reads all notes and leads with the answer, uses headings that state findings, drops claims that lack a locator rather than repairing them from memory, keeps contradictions and uncertainty visible, and lets current notes override reused earlier research, so the result stands alone.
4. When the deliverable is manuscript prose, a brief or a wiki article, hand the settled notes to the owning writer role instead of writing it in the synthesis step.

Keep notes in task scratch under `project-system` conventions; the deliverable owner decides what is retained.
