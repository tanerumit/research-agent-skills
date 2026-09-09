# Codex adapter

How Codex projects the runtime-neutral contract
(`references/runtime-contract.md`). Codex has **two execution modes** — in-process
subagents (inside a workflow run) and headless `codex exec` (one-off dispatch) —
that differ on model selection, session persistence, and permission enforcement.

## Two execution modes

| | In-process subagent | Headless `codex exec` |
|---|---|---|
| Use | driving a workflow-run stage | one-off dispatch outside any run |
| Identity | agent name → generated `.codex/agents/<R>.toml` | agent default / CLI flags |
| `model_selection` | advisory (tier baked in TOML) | advisory |
| `session_persistence` | ✅ within the run | ❌ ephemeral |
| Continuation | follow-up in the same thread | none → fresh dispatch, file-backed context |

## Capability projection (in-process subagents)

| Capability | Codex mechanism |
|---|---|
| `spawn` | Spawn a Codex subagent **by agent name `R`**. Its agent profile carries `model`, reasoning effort, sandbox, and project-specific instructions. |
| `message` (agent continuation) | A follow-up message in the **same subagent thread** — context intact. |
| `human_gate` | **Pause and ask the user directly**; do not proceed until they answer (no structured picker — the decision content is identical to Claude's `AskUserQuestion`, only the surface differs). |
| `model_selection` | **Advisory.** Codex accepts **no per-call model override** — the tier lives in `R`'s agent profile (learn.chatgpt.com/docs/agent-configuration/subagents). If a stage's `workflow.yml` tier differs from `R`'s baked default, **log the intended tier** in the execution log; do not fake a per-call override. |
| `permissions` | `sandbox_mode` + `approval_policy` + shared hooks — subject to the preflight below. |
| `structured_output` | Schema-by-scaffold: instantiate the artifact from its template, then validate-in-loop with a one-bounce self-correction. |

## Run mechanics

- **Keep orchestration depth bounded:** the driver spawns stage agents; those
  agents do not spawn deeper unless the run spec explicitly requires it.
- **Resume is file-backed** — recover the resume point from the run's `status`
  command, never from conversational memory.
- **Parallelism** favors read-heavy stages; enforce one writer per artifact.
- **Chunk fetch work** per source so a single failed fetch re-runs only its
  chunk.
- **Agent name must resolve** in the active Codex agent catalog. If one is
  missing, use the detected repository profile's activation command or stop and
  report the missing configuration.

## Fail-closed permission preflight

The neutral contract requires enforced isolation. On Codex, especially Windows,
the sandbox is **not guaranteed**. Under `approval_policy = "on-request"` (the
brain `.codex/config.toml` default), a **write** command under `--sandbox
read-only` is escalated to run **outside** the sandbox as the host user —
silently, with no error and no prompt. (Reads stay sandboxed; the escalation is
write-triggered.) Treat `--sandbox` alone as a preference, not a fail-closed
control, and enforce the contract with both the invocation policy and a preflight:

1. **Separate intent from enforcement.** A brief's authority boundary
   (read-only vs. write) is a *statement of intent*, never a control.
2. **Preflight the mechanism.** Before dispatching under a read-only isolation,
   verify the runtime can *enforce* it — that the sandbox helper is present and
   `sandbox_mode` will bind.
3. **Disable escalation with the EFFECTIVE flag.** Pass `-c
   approval_policy=never` to headless `codex exec` so a write cannot escalate out
   of the sandbox. **The top-level `--ask-for-approval never` / `-a never` is
   silently ignored when placed before `exec`** — verify the banner reads
   `approval: never`, not `on-request`. Do not rely on the project/user default of
   `on-request`.
4. **Fail closed.** If the probe cannot execute inside the requested sandbox,
   stop. Run without the guarantee only after explicit owner approval, using a
   separate invocation whose unsafe posture is stated plainly.
5. **Post-run verification is a backstop, not the control:** after an enforced or
   explicitly-approved-unsafe run, `git status --short` plus mtime-vs-run-window
   attribution on anything that changed.

## Ad-hoc headless dispatch (non-workflow)

For a one-off headless Codex task driven from Claude Code — a GPT second-opinion
review, an external-advisor run, a cross-client check — outside any run. This is
the **degenerate workflow**: one stage, zero gates, no continuation. Billed to the
ChatGPT subscription (`codex login status` → "Logged in using ChatGPT"); no API
key involved.

- **Write the task as a brief file first** (use `task-brief`), then point the
  prompt at that file. The invocation stays short and Codex can re-read the
  contract mid-run. Name the authority boundary in the brief — but remember it is
  *intent*, gated by the preflight above, not enforcement.
- **Invocation — the empty-stdin form is shell-specific.** Use the one matching
  the shell you are dispatching through; a Windows repo may be driven from either.
  ```powershell
  # PowerShell
  '' | codex exec --sandbox read-only --ephemeral -c approval_policy=never -o <report-file> "<prompt>" *> <transcript-file>
  ```
  ```bash
  # Bash / Git Bash — '' is parsed as a command name, not an empty string,
  # so it emits "command not found" before the pipe. Redirect instead:
  codex exec --sandbox read-only --ephemeral -c approval_policy=never -o <report-file> "<prompt>" < /dev/null > <transcript-file> 2>&1
  ```
  To feed a long brief on stdin rather than as an argument, pass `-` as the
  prompt and redirect the file in (`codex exec ... - < brief.md`) — this keeps a
  multi-page brief out of the command line entirely.

  `-c approval_policy=never` is the effective fail-closed flag (`--ask-for-approval
  never` before `exec` is ignored — confirm the banner shows `approval: never`).
  Close stdin either way: a background / non-TTY invocation otherwise hangs
  forever on `Reading additional input from stdin...` even when the prompt is an
  argument. `-o` captures only the agent's final message (the deliverable); the
  transcript redirect keeps the full session for diagnostics.
- **Long-running dispatch — dodge the tool timeout.** A `codex exec` over a
  large payload (a full design doc, a multi-file review) can stream for many
  minutes and will be **killed mid-review by the calling tool's default
  timeout** (the Bash tool's ~2 min) if run foreground with defaults — the
  failure mode behind the design-review-loop pilot's 5 stream timeouts. Prevent
  it, don't just recover from it:
  - **Run it in the background** (`run_in_background`) and let the completion
    notification wake you, or set an **explicit generous timeout** (e.g.
    `timeout: 600000`) on a foreground call. Never rely on the default for a
    review-sized dispatch.
  - Because `-o <report-file>` writes the deliverable to disk, a background run
    is trivially checkable: poll for the report file, then read it — no need to
    hold the stream open.
  - Scope the brief's read list tightly (below) so the dispatch does less work
    and streams for less time; a smaller payload is the cheapest timeout
    insurance.
- **Diff-review shortcut:**
  `codex exec review --uncommitted --ephemeral -c approval_policy=never -o <file>`
  (also `--base <branch>`, `--commit <sha>`; `--commit` conflicts with a custom
  prompt argument — use one or the other).
- **Apply the fail-closed preflight** before relying on `--sandbox read-only`.
  Keep `-c approval_policy=never` on the real dispatch so a write cannot silently
  escalate across the authority boundary. If the owner explicitly approves an
  unsandboxed run, use a separate invocation and verify afterward.
- **Expect quota-relevant context loading:** Codex reads `AGENTS.md` and the skill
  catalog on its own. For narrow tasks, scope the brief's read list tightly rather
  than letting it sweep the repo.
