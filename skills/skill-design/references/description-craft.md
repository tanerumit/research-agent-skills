# Description craft

Use when creating or changing a skill's routing description.

## Draft the contract

State the tasks, contexts, or symptoms that should load the skill, followed by the near-miss exclusions needed to distinguish adjacent capabilities. Use terms a user or practitioner would recognize. Describe when to load the skill rather than summarizing its procedure.

Keep wording concise; about 600 characters is a useful starting budget, subject to the runtime's actual limits. Cue counts and punctuation are not quality requirements. Preserve a consequential exclusion before adding another synonym. Neither undertriggering nor overtriggering is universally preferable: weigh the cost of missing the capability against unnecessary instructions and misrouting.

## Check scope and examples

- Compare the promise with the body and relevant sources. A domain-named skill should cover its declared domain; explicitly name a narrower workflow scope when that is intentional. Avoid a caller's private stage or file names unless those are the skill's actual public interface.
- Inspect a few realistic requests that should trigger it, a paraphrase without the skill's name, and the closest request that belongs elsewhere. Check that the wording distinguishes them without depending on exact keyword matches.
- If those examples reveal overlap, clarify the decision boundary before adding more cues. Use `skill-maintenance` for measured trigger tests when the routing risk warrants them. Example inspection alone is not behavioral evidence.
