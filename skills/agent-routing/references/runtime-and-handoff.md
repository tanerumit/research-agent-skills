# Runtime allocation and handoff

Load this when selecting a fork's context, model/effort override, generic role surface, or continuation. Use the active runtime's live capabilities; names, defaults, and override precedence can change. Rule 7 holds the packet contents.

- Separator or case normalization of a registered role's identifier (Codex registers `python_engineer` for `python-engineer`) does not create a second role; dispatch with the catalog's form and label with the kebab-case slug.
- Prefer the named-role surface. On a generic-only surface, run a selected role only with its complete contract supplied; if neither is possible, handle the task inline and state the unavailable capability.
- Check supported fork modes and model/effort combinations separately. Some runtimes inherit conversation history by default; others start fresh. On the current Codex collaboration surface, `fork_turns: "all"` inherits history but rejects model/effort overrides, while `fork_turns: "none"` permits supported overrides with a complete handoff. Verify the live API before depending on that behavior. A requested override is not evidence that it took effect.
- Respect explicit pins and role instructions. If a capability requirement cannot be met without dropping the role contract, hold the dependent task and report the conflict. A provider alias is not a universal model mapping.
- A continuation is another call to an existing worker, counted separately from a unique agent. State any newly authorized scope in it explicitly; the worker cannot infer permission to broaden its assignment.
