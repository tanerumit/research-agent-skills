# Size and splitting

Use when instructions are costly to read, repetitive, or above the advisory thresholds in `SKILL.md`. Size prompts a review; it does not by itself block a commit or release. Keep required conformance failures separate from size advice.

## Review the reading path

Estimate what a normal invocation must load: the body plus mandatory references and further dependencies. Report word counts as a proxy unless tokens were actually measured. A short body that force-loads several references can cost more than one coherent file.

First remove repeated rules, generic advice, obsolete policy, and incident history that no longer helps a decision. Then make optional loads conditional. Only split remaining material when a reader can use one part independently. Several questions may share a destination when they need the same guidance; one destination per router line is not a requirement.

## Split without losing the contract

Keep decision gates and safety invariants in the body. Move detailed procedures, examples, or catalogs behind explicit load conditions at the relevant decision or phase. Check both sides of the split for missing context and duplication.

Preserve real links to existing files. Mark illustrative filenames as examples and avoid formatting them as actionable package paths. Repair genuine broken dependencies; inspect a checker's evidence before treating a placeholder warning as a missing file.

An overrun can be justified when splitting would duplicate context or force every caller to load both files. Explain that tradeoff briefly; do not trim a necessary contract to satisfy a size heuristic.
