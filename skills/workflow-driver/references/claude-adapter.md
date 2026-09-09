# Claude Code adapter

How Claude Code projects the runtime-neutral contract
(`references/runtime-contract.md`). A run's own driver carries its gate copy
and dispatch prompts; this reference only maps runtime capabilities.

## Capability projection

| Capability | Claude Code mechanism |
|---|---|
| `spawn` | `Agent(subagent_type=R, model=M, …)` — the role name is `subagent_type`; the tier is enforced per call. |
| `message` (agent continuation) | `SendMessage` to the same agent handle — context intact. On a `revise` verdict, continue the original builder with findings only; never re-dispatch fresh unless continuation fails (log the fallback). |
| `wait` / barrier | The `Agent` tool return; `parallel` awaits all thunks before returning. |
| `human_gate` | `AskUserQuestion` — structured picker; the run pauses until the user answers. |
| `model_selection` | The `model` param on `Agent` — **enforced per call**. Honor the stage tier from the run spec, including any runtime-local override the project declares. |
| `permissions` | Permission mode + settings allowlist + hooks (`PreToolUse`). Isolation is a real runtime control. |
| `session_persistence` | The subagent thread persists across follow-ups within the run. |
| `structured_output` | The `schema` option forces a StructuredOutput tool call; validation happens at the tool layer and the model retries on mismatch. |

## Dispatch discipline

- **Keep the builder's handle** across the Audit loop so a `revise` continues the
  same agent (contract: continuation, not re-dispatch).
- **Prefix each spawned agent's `description` with its role name** (`role: task`;
  `anon:` for the generic agent) so the progress line shows the acting persona.
- **Match each subtask to the best-fit registered role** and set `subagent_type`
  accordingly; use the generic agent only when no role's scope matches.
- **A role activated during the session is not spawnable at once.** The
  harness refreshes its agent list on its own schedule (about 40 minutes
  after a `brain refresh --agent-system` in one observed run), so re-running
  activation does not make `subagent_type` resolve. Bridge the gap with the
  generic agent, its prompt opening with "read `<role file>` first and follow
  its Scope, Rules, Verification, and Output as your operating contract", and
  label it `<role> (via anon): <task>`; switch back to the named type once it
  appears.
- **One writer per artifact** even under `parallel`; favor parallel read-heavy
  stages.
- **Tracked waits only — and don't trust the wake.** When a spawn's brief has
  it launch a long-running external (model run, build, full pipeline), the
  brief must instruct it to block on completion via a harness-tracked
  mechanism, preferring **foreground incremental polling within the turn**
  (short poll commands every 1–2 min, useful work between polls) over
  yield-and-wait: completion wakes to a yielded subagent can silently drop.
  Yielding with only *untracked* watchers armed is always a stall.
- **Resume-brief-on-yield.** A spawn may end a turn mid-run ONLY after writing
  a current "Resume point" to its file-backed report: what is running, where
  its log/exit code lands, and the exact next step. This is what lets a dead
  agent be replaced by a fresh spawn at minutes of cost — transcripts are
  ephemeral; the report is the durable state.
- **Driver watchdog for supervised runs.** For any spawn supervising a run
  longer than ~10 min, the driver arms an independent tracked watchdog in its
  OWN session (poll a filesystem milestone of the run + the spawn's
  report mtime for staleness, with a generous timeout) so a stalled or dead
  spawn wakes the driver without depending on subagent notification delivery.
  For runs over ~30 min, prefer the structural split: the DRIVER launches and
  waits on the heavy run as its own tracked background task, and agents only
  do bounded cognitive work (implement before, verify after).
- **Agent handles are volatile across session rollovers.** After a context
  summarization / session change, subagent transcripts may be unrecoverable
  (`SendMessage` → "no transcript found") and pending wakes lost. Immediately
  verify every in-flight agent (report mtime, process table) instead of
  waiting for notifications that will never arrive; if the handle is dead,
  spawn a continuation from the file-backed state.

## Permissions

Claude enforces isolation through the permission mode, the settings allowlist, and
`PreToolUse` hooks — these are genuine controls, so the fail-closed rule is
normally satisfied without extra work. The neutral contract's fail-closed
requirement still holds: if a required isolation cannot be enforced (e.g. a hook
that should block an action is absent), pause for approval rather than proceeding.
