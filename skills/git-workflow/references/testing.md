# Testing Git Workflow

Load when changing this skill, its scripts, configuration resolver, hooks, or
worktree state machine.

Run both test trees explicitly in one invocation:

```powershell
python -m pytest skills/git-workflow/tests skills/git-workflow/scripts/tests -q --import-mode=importlib
```

The repository's default `testpaths` does not discover these skill-local
trees. `--import-mode=importlib` is required because both contain a file named
`test_worktree_session.py` without package markers; the default import mode
aborts collection rather than running a partial suite.

- `tests/` covers in-process versioning, preset, seed, provision, and launcher
  behavior.
- `scripts/tests/` drives the worktree lifecycle, atomic task-lane state
  machine, and hooks through subprocess entry points.

Report the single combined result. Passing only one tree is not a valid skill
verification.
