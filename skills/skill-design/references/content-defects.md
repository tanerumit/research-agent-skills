# Content defects

Load at the author self-check and in any skill or role content review. This file is the single home of the defect list; other skills point here instead of restating it. Each entry gives the defect, a test you can run by reading, and the usual fix.

## Restatement

The same rule appears as a rule, again as a procedure step, and again as a check. Copies drift, and the reader cannot tell which one governs. Keep the rule where it is acted on and delete the others. Example: "run the scorer" stated in the principles, step 4 and the completion checks keeps only step 4.

## Default behaviour

Delete the sentence and ask whether a capable agent's result would change. If not, the sentence costs reading time and dilutes the rules that matter. Delete it, or replace it with the owner-specific version. Example: "write clear commit messages" goes; "never add AI attribution lines" stays.

## Field digest

A paragraph summarizes a field but cannot be put as "when X, do Y". It reads as knowledge and changes no decision. Turn it into decision rules; move provenance to the bibliography. Example: a paragraph on the history of trunk-based development becomes "when a branch lives longer than a day, rebase daily".

## Ceremony

A gate, ledger, stage or approval that caught nothing the last several times it ran. It costs every use and protects against no named risk. Remove it, or tie it to the risk it guards and the condition under which it runs. Example: a triage step that accepted 124 of 128 findings is ceremony.

## Stale pointer

A named skill, file, command, flag or section no longer exists, or has moved. The agent follows it, fails, and improvises. Repoint it to the current home or delete it. Example: a step that says "use `bug-diagnosis`" after that skill was merged into the language skills.

## Contested authority

Two files govern one topic, or their examples disagree. The agent picks whichever it read last. Name one authority; the others point to it in one line. Example: two skills each define how much testing a change needs, with different defaults.

## Inseparable pair

Every task of one kind loads two skills together. The split doubles routing decisions and reading cost without serving a separate task. Merge them; the smaller one becomes a reference with a load condition. Example: every map task loaded both a plotting skill and a cartography skill.

## Missing owner cases

Take three real recent tasks for the skill. If each gets only general advice, the skill adds little beyond what the agent already knows. Add the owner's actual cases, conventions and decisions, usually in a reference. Example: a plotting skill with no rule for the owner's house figure sizes or palettes.

## Hedged rule

A rule followed by a caveat that cancels it ("do X, though Y may be preferable where appropriate"). The agent can justify either choice. State the default, then the exception as a condition. Example: "Use one commit per task. Split it when two changes need separate rollback."

## Self-reference

Lines about how the skill was built, scored, versioned or reviewed. They do not help a task and age fastest. Move them to `HISTORY.md` or the commit message. Example: "this section was split from the body after the September review" is history, not instruction.

## Unconditional reference

A reference with no load condition, or one that every path through the procedure loads. The agent loads it always or never, so progressive disclosure fails either way. State the condition at the step that needs it, or fold the content into the body. Example: "see `references/details.md`" in a list, with no step naming when.

## Hollow check

The stated verification can pass while the outcome is wrong. It gives false assurance at the exact point a reader stops looking. Check the outcome, not a proxy for it. Example: "the scorer passes" as the check for a description change, when the scorer cannot see routing.

## Hard-wrapped prose

In Brain-owned skill and role Markdown, open the source and check whether a continuous paragraph, including prose inside a list item, spans multiple physical lines merely to fit a column width. Join those lines with spaces so the editor wraps the paragraph at its pane width. Rejoin a word or path split at a line-end hyphen or slash without a space (`good-` + `performance` becomes `good-performance`); a suspended hyphen keeps its space (`pre- and post-impact`). Keep real paragraph breaks, list boundaries, code blocks, tables, YAML formatting and meaningful Markdown line breaks intact. Fix formatting findings during an authorized edit or remediation pass. In a read-only review, record the file and lines for correction.

## Using the list

Read the changed parts once per defect. Report a defect only with its location and consequence. An empty result is valid. Defects that need observed behaviour to settle, such as whether a sentence is default behaviour for this runtime, go to `skill-maintenance` for a with-and-without run.
