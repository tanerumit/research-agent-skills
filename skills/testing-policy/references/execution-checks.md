# Execution checks

Load when verification runs in a borrowed environment, an unfamiliar or changed runtime contract, or a detached process. Reuse established runtime evidence while its executable, configuration, checkout, and invocation remain applicable; do not probe afresh for every ordinary check. For an unfamiliar contract, observe the success path and a rejected or failed control when failure handling matters. If cancelling a check, stop its process tree and establish terminal state before starting a replacement.

When borrowing an environment from another checkout, confirm the command's effective working directory and test/source roots before accepting its result. Record those roots with the candidate identity; a recorder's checkout does not prove where its child command ran. Pixi named tasks default to the workspace root unless the task's `cwd` overrides it. Use `pixi run --executable` to bypass named-task resolution when running an executable from the caller's directory; confirm the effective runtime root in its output or a probe.

Before overriding pytest's `--basetemp`, check path-classification and Git tests. Keep outside-checkout fixtures outside it: Git search ceilings do not change path containment. Keep logs in project scratch independently of fixtures.

For a detached check, identify the process and wait for termination. Record its exit status and validate the output against the intended candidate, checkout, inputs, and log. A file's existence or one expected header does not prove completion. If evidence cannot be attributed, report it as unverified and rerun only when the correct invocation can be established.

## Saved-artifact compatibility

When a change promises to read, resume or reuse previously saved artifacts, check representative pre-change artifacts before costly fresh-run tests. Exercise the actual consumer and its integrity, version and identity guards; creating new artifacts does not establish backward compatibility. Use a disposable copy when the check can write, and verify any promised preservation of saved bytes. If no pre-change sample is available, report compatibility as unverified; do not substitute fresh output.
