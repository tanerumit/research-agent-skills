# Instruction examples and edge cases

`SKILL.md` owns the rules and verification requirements. Consult the examples below for the relevant decision; this file is not a second checklist. Paths and commands in these examples are illustrative, not package dependencies or commands to execute without inspecting the target repository.

## Shell and loader failures

A command can name a real tool and still invoke the wrong operation. In PowerShell, `R` can resolve to `Invoke-History`; an example such as `R -q -e "..."` can therefore fail before reaching R. Inspect command resolution in the repository's actual shell.

A command can also reach the intended tool but omit required setup. For an R package, `Rscript -e "testthat::test_file(...)"` may leave package functions unavailable, while the package's `devtools::test(filter = "...")` entry point loads the expected context. Choose from the repository's actual tooling.

Interpret the result separately from invocation validity:

| Observation | Instruction decision |
|---|---|
| Wrong executable or missing loader | Correct the invocation. |
| Correct test runner reports an existing failure | Retain the valid command; report the failure separately. |
| Command needs credentials, costly work, or unauthorized writes | Disclose why execution was deferred. |
| Broad command includes exploratory outputs | State its scope or cost when that prevents misinterpretation. |

## Reverse staleness

Suppose an instruction claims "one submodule per workflow." Every linked path may still exist, so a forward link check passes. A newly tracked analysis directory can nevertheless falsify the claim. Inspecting the actual directory and submodule inventory reveals what checking the old links cannot.

Likewise, a documented dry-run command may still execute successfully while an auto-loaded profile suppresses the reasons its instructions promise to display. Its configuration is part of the evidence for the documented behavior.

## Tested contracts and agent decisions

Suppose a workflow runner's docstring and tests specify seven skip and exit-code cases. Copying all seven into `AGENTS.md` creates another maintenance surface. The useful instruction might instead identify the verification entry point, any constraint needed before invoking it, and the test owning those cases.

If a test expects behavior that conflicts with an explicit repository policy, that disagreement needs investigation. Passing tests alone do not decide whether the implementation or the policy should change.

## Local coverage and shared rules

A personal repository may safely inherit an established user-level rule. A repository used by collaborators or automation may need the same rule locally because those consumers do not load that user's instructions. Broad applicability alone is therefore insufficient evidence for hoisting.

## Instruction boundaries

| Candidate content | Likely home |
|---|---|
| Required validator for generated exports | Agent instructions, if needed before deeper reading |
| Full schema and field inventory | Maintained reference or executable schema |
| Why the export format was selected | Decision record |
| Last week's export failure and repair | Task record, ledger, or Git |
| An occasional export recovery procedure | Workflow document or skill |

A repository with several document classes may need one short routing rule to prevent repeated misplacement. It rarely needs the entire taxonomy copied into its always-loaded instructions.

## Passive references and imports

An illustrative lookup entry is "For component boundaries, see `docs/architecture.md`." A prerequisite entry is "Before changing component boundaries, read `docs/architecture.md`." Both lead with context; only the second requires reading before acting. A bare path supplies no load instruction. A Claude import such as `@docs/architecture.md` requests imported content, increasing reading cost regardless of whether that task needs it.

The scaffold in `template.md` generates only canonical `AGENTS.md`, shared by Claude, Codex, and Copilot. Do not add a provider-specific importer; follow the parent skill for legacy migration and runtime discovery checks.
