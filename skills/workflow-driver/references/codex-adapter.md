# Codex adapter

Load for a Codex stage or a one-off headless `codex exec` dispatch. Headless execution may be ephemeral or resumable depending on the selected mode and current CLI; do not infer persistence from the word “headless.”

## In-process stages

Drive them from `runtime-contract.md`. Codex enforces isolation through the sandbox mode together with the approval policy, so the escalation hazard and preflight in headless step 2 apply to in-process stages too.

## Headless dispatch: canonical recipe

For one review outside a declared run, do not create run state or load the neutral contract; `SKILL.md` Operating Rules apply directly. For a stage inside a run, add its existing stage identity, budget, and validator to the same recipe. A same-family model reached through a different CLI is a separate reviewer, but not cross-family evidence. Give the reviewer the artifact and its criteria, not the author's reasoning or the coordinator's verdict (Operating Rule 2).

1. **Bound input and authority.** Put a substantial brief in a file if useful; name exact targets, read-only/write authority, requested output, and checks. Confirm current `codex exec --help`, selected account/runtime, supported flags, and output mode. Choose an ephemeral run for a one-off review only when that is intended; use supported resume/fork behavior when the run spec requires continuation.
2. **Establish isolation.** For required read-only work, inspect the effective sandbox and approval policy, then preflight: under the intended sandbox and approval settings, attempt a harmless write to a scratch location and require that it is denied, not escalated to run outside the sandbox as the host user. Reason: in the recorded failure an approval policy that allowed escalation turned a read-only sandbox into a preference, and reads did not reveal it because only writes escalated. If the preflight fails, hold under Operating Rule 4 and label any authorized weaker run. A missing Windows sandbox helper is a failed preflight, not transcript noise.
3. **Invoke and wait.** Close stdin for a noninteractive call, select the verified sandbox and approval options, capture the final output and transcript separately, and set a timeout suitable for the bounded task. After verifying these flags against the current CLI, a one-off shape in PowerShell is:

   ```powershell
   '' | codex exec --sandbox read-only --ephemeral -c approval_policy=never `
     -o <report-path> "<bounded prompt>" *> <transcript-path>
   $exitCode = $LASTEXITCODE
   ```

   In Bash or Git Bash, close stdin with `< /dev/null` instead, because Bash parses `''` as a command name rather than an empty string to pipe:

   ```bash
   codex exec --sandbox read-only --ephemeral -c approval_policy=never \
     -o <report-path> "<bounded prompt>" < /dev/null > <transcript-path> 2>&1
   exit_code=$?
   ```

   These commands are recipes to verify, not proof that a sandbox bound or that the effective approval policy changed; step 2's preflight is the proof. Run a long task with an explicitly adequate timeout or supported background process tracking.
4. **Validate the result.** Wait for a terminal process; a report file appearing does not establish completion. Check exit code, report identity, required content/schema, and side effects. Compare relevant working-tree targets before and after and attribute any changes; a post-run diff is a backstop, not isolation enforcement. Record settings under Operating Rule 3. Report incomplete work as incomplete.
5. **Recover once state is known.** Under Operating Rule 5, preserve the transcript and partial report and identify the exact input revision and output path. Use supported resume when suitable; otherwise make a fresh bounded dispatch with the saved brief. Follow the host circuit breaker and any run-specific limit.

`codex exec review` may provide a diff-review shortcut when the live CLI supports the requested scope. Apply steps 2–5 to it unchanged; do not assume its default sandbox.
