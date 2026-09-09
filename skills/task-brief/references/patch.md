# Patch-only format

A compact execution artifact: unified diff plus validation commands, with no surrounding prose.

## Purpose

Use when the user explicitly asks for `patch only`. The output is a response format, not a project artifact — it captures a code or text change for the user to review and apply without narrative framing.

## File placement

Output inline as the response. Do not save as a separate file unless the surrounding workspace explicitly requires it.

## Structure

Use this exact shape:

```text
--- a/path/to/file
+++ b/path/to/file
@@ ...
-old line
+new line

Validation:
- exact-command-1
- exact-command-2
```

## Constraints

- Output only a unified diff and exact validation commands — no preface, commentary, summary, or explanation.
- Keep file paths exact.
- If a validation command is required but unknown, use `<PLACEHOLDER>` rather than guessing.
- If no validation applies, state it on a single line after the diff: `Validation: none`.
