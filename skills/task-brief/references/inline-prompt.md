# Copy-ready prompt

Load when the user asks for a prompt to paste into another agent.

The recipient starts with none of this session's context, so the prompt carries the four essentials from `SKILL.md` and whatever the recipient cannot find on its own. That usually means three things:

- **What the result is for.** The purpose lets the recipient judge trade-offs the prompt did not anticipate.
- **What is already established or ruled out, and how.** Without it the recipient repeats the work or reopens a settled question.
- **Where the difficulty lies.** When an obvious approach is wrong, say so and name the right one, or the recipient may solve an easier problem and report success.

```text
Work in <project or relevant context>. Read <applicable project instructions>
and <specific task inputs>.
<What the result is for. What is already established or ruled out.>
Complete <outcome> within <explicit restrictions>.
<Concrete work, including the hard part.>
Done when <acceptance checks>.
Report the results, which of them you verified and which you assumed, and
any material blocker.
```

Use exact known paths and commands, and mark material unknowns plainly. When the user asks for the prompt alone, return one copy-ready block with no surrounding explanation.
