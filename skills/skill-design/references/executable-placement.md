# Executable placement

Load this guide when a skill will add, absorb, move, or depend on executable
code. Choose the code's owner before choosing its directory.

## When executable support belongs with a skill

Watch for work that every invocation would otherwise repeat — the same helper
script, the same multi-step setup. Recurring identical steps across uses are
the first signal that executable support may belong with the skill, so bundle
the work once and point the skill at it rather than letting each run reinvent
it. Classify its ownership with the three homes below before choosing a
directory.

## Three code homes

### Skill-private executable

Place code under `<skill>/scripts/` when all of these hold:

- one skill is the unambiguous capability owner;
- the executable implements that skill's repeated deterministic work;
- it is invoked as part of the skill rather than as general host maintenance;
- the complete implementation, assets, and tests can travel with the skill;
- inputs, outputs, paths, and configuration are explicit or injectable;
- dependencies are declared or checked with actionable failure messages;
- it can run and be tested outside the repository where it was authored.

The skill explains when to run the executable and how to interpret its result.
The script owns deterministic mechanics, not judgment that belongs in the
skill's operating rules.

### Host application code

Keep code with the host application when it:

- backs the host's public CLI, CI, hooks, installation, or recovery path;
- reads or changes host-specific state, schemas, manifests, or lifecycle
  invariants;
- coordinates several subsystems or skills;
- must remain usable without an agent or without activating a skill;
- is tested primarily through host-level integration tests.

The relevant skill may invoke the host's public command or document its policy.
Co-location is not required for capability ownership, and moving host code into
a skill does not make it portable.

### Shared tool or library

Use a shared package or tool location when several independent skills, host
subsystems, or human workflows need the same implementation and no single skill
is its natural owner. Give it a stable API or CLI and let each skill reference
that interface. Do not copy the utility into multiple skill packages.

## Dependency direction

Prefer these arrows:

```text
host CLI -> host libraries and stateful operations
skill -> its private package-local executable
skill repository profile -> host public CLI
multiple consumers -> shared library or tool
```

Treat this arrow as a design exception:

```text
host application -> skill-private implementation
```

Allow the exception only when the skill package is intentionally a formal
runtime dependency with a stable import path, version compatibility policy,
dependency declaration, and useful missing-package failure. Otherwise extract
the shared implementation or keep it with the host.

## Portability contract

A directory move is not a portability change. Before calling a skill-local
executable portable, verify:

- no absolute paths or fixed ancestor-depth assumptions;
- no undeclared imports from the authoring repository;
- explicit path flags or package-relative resources;
- environment variables and config files are optional, documented inputs;
- safe defaults outside the authoring repository;
- external commands and Python packages are detected before work begins;
- machine-readable or bounded output when an agent consumes the result;
- idempotency or dry-run behavior where writes are consequential;
- standalone subprocess coverage in a temporary directory outside the host
  repository;
- host-specific defaults live in an optional profile or thin adapter.

## New-skill test

Do not create a skill merely to hold a script. A new skill needs an independent
routing contract, reusable judgment or method, non-goals, and verification
behavior. When the code is deterministic but does not need agent judgment,
keep it as a tool or library and reference it from existing skills.

## Placement review

For a proposed move, record:

1. capability owner and consumers;
2. current host-state and path dependencies;
3. selected code home and rejected alternatives;
4. public invocation contract;
5. dependency and configuration contract;
6. standalone and host-integration tests;
7. compatibility or deprecation plan for existing callers.
