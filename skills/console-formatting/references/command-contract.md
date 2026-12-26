# Command contract

Load when designing or reviewing a command's interface in any implementation language: arguments, subcommands, help, exit codes, configuration precedence, automation behaviour, or compatibility. The implementing engineer keeps ownership; a separate design handoff is useful only when one is independently commissioned. Programmatic APIs, web APIs, and prose guides are out of scope.

## Workflow

1. Inspect the existing parser, callers, help, and intended human and automation users. Identify the changed surface and compatibility constraints before proposing new flags.
2. Specify arguments and subcommands together with the relevant behavioural contracts: flag/environment/config/default precedence; stdin, stdout and stderr; exit codes; prompts and non-interactive operation; cancellation, partial completion and recovery; deprecation and machine-output schema stability. Mark irrelevant dimensions explicitly instead of adding features to complete a checklist. Where a dimension has no established project convention, use the defaults below; existing conventions win.
3. Settle the contract before terminal presentation and output modes, which follow the layout contract in `SKILL.md`. Use `ui-mockups` when an interactive terminal preview would improve layout review.
4. Derive verbs shared by dispatch, help, completion and wrappers from one declaration. Check closure against the authoritative parser, with explicit exclusions for internal entry points. Avoid independently maintained lists that can share omissions.
5. Walk through normal use, invalid input and unattended execution. Check that errors, help, exit status and output modes describe the same behaviour. For existing commands, identify affected consumers and migration needs before accepting a breaking change.

## Ownership and output

For implementation work, apply the contract directly with the language owner's checks. For design-only work, return a scoped specification and its implementation owner without changing code. For usability review, return ranked findings with location, consequence and improvement direction; distinguish usability defects from implementation defects.

Use `design-exploration` for alternatives and user-led exploration, `design-document` when a consequential decision needs durable rationale, and `task-brief` when a settled design needs a durable implementation assignment. Use `project-system` for entry-point placement or scaffolding, and `software-documentation` for README structure. Scale these to the requested deliverable.

## Default conventions

These are defaults, not mandates: an existing project or command-tree convention wins, and a deliberate deviation is recorded once in that convention, not per command.

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Success, including a calm no-op ("nothing to do") |
| `1` | Runtime failure: the command ran and the operation failed |
| `2` | Usage error: invalid arguments or flags (argparse's and most parsers' default) |
| `3`–`125` | Command-specific outcomes, only when automation must distinguish them; document each in help |
| `130` | Interrupted by Ctrl-C (128 + SIGINT); clean up partial work first |

A check or status command that finds problems exits non-zero (usually `1`) so scripts can gate on it. Never exit `0` after printing an error.

### Streams

- **stdout** carries the result: the report, the data, or the `--json` document.
- **stderr** carries diagnostics: errors, warnings, progress, and prompts.
- Piping stdout to another tool must yield only result data; a progress bar or warning on stdout corrupts it.

### Flags and arguments

- Long flags are lowercase kebab-case (`--dry-run`); reserve short flags for frequent options.
- Common names keep their usual meaning: `-h/--help`, `--version`, `-v/--verbose`, `-q/--quiet`, `-n/--dry-run`, `-f/--force`, `--json`.
- Boolean flags default to off; negate with `--no-<name>` only when the default is on.
- Support `--` to end option parsing so operands beginning with `-` pass through unchanged.
- Destructive operations require an explicit flag or confirmation, never a positional default.

### Configuration precedence

Resolve each setting from the highest-priority source present: command-line flag > environment variable > project config file > user config file > built-in default. Namespace environment variables with a tool prefix (`MYTOOL_`). `--verbose` output or a `config` subcommand should be able to show where an effective value came from.

### Interactive versus unattended

- Prompt only when stdin is a TTY. When it is not, fail with an actionable error naming the flag that supplies the answer (for example `--yes`) instead of blocking.
- Provide a non-interactive path (`--yes`, explicit arguments) for every prompt.
- Detect TTY per stream: colour and progress follow stdout/stderr, prompts follow stdin.

### Machine output

- `--json` writes one document to stdout, with no banners, colour, or human glyphs.
- Treat its schema as a public contract: add fields compatibly; renaming or removing a field, or changing its type, is a breaking change that needs a deprecation path or a version field.
- Errors in `--json` mode still exit non-zero; emit a structured error object only if the schema declares one.

### Colour

Honour `NO_COLOR` (any non-empty value disables colour) and disable colour when the stream is not a TTY. Colour choice, glyphs, and layout follow `colour-and-glyphs.md` and the layout contract.
