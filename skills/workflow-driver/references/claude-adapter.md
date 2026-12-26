# Claude Code adapter

Load when a declared run uses Claude Code, after `runtime-contract.md`. This file adds only what is specific to Claude Code.

## Dispatch

- Prefix a worker's visible label with its canonical role slug. A provider-file path alone does not activate a role, and a runtime refresh does not make a newly registered role spawnable in the current session; treat such a role as missing (the contract's role rule).
- A call's model or effort field does not necessarily override a role pin or project policy; record what took effect (Operating Rule 3).
- Continue a worker through the live follow-up surface while its handle is valid. Handles and transcripts can be lost across a session rollover, so plan on re-priming a replacement from the stage brief and file-backed state (Operating Rule 5).
- Start a review or audit stage as a new agent briefed with the artifact and its criteria. A fork inherits the coordinator's whole conversation and a follow-up message continues the author's, so neither is the fresh context Operating Rule 2 requires.

## Long-running stage workers

The coordinator owns a long deterministic run (`runtime-contract.md` § Compute stages). These two rules cover a worker that still has to yield while an external process runs.

- **Write the resume point before yielding.** A worker that may end its turn while an external process is still running first writes a current resume point to its file-backed report: the process identity, where its log and exit code land, and the exact next step. The coordinator states this in the worker's brief. Reason: when the handle or transcript is lost, that report is the only state a replacement can continue from.
- **Watch supervised runs from the coordinator.** For a supervised run long enough that a stall would be costly, the coordinator watches the run itself — a filesystem milestone and the report's staleness, with a timeout — and does not rely on the worker's completion notification. Reason: a completion wake can be dropped silently; a recorded stall went undetected for 45 minutes.

## Isolation

Claude Code's enforcement mechanisms are the permission mode, the tool allowlist, and hooks. Prove the one a stage relies on before dispatch (Operating Rule 4). A worker's tools come from its role definition: a brief that says read-only removes no write tool, so read the role's tool list before relying on it. A worktree separates one worker's file writes from another's; it does not separate the Git stash, linked directories, or caches they share.
