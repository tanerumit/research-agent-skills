"""The write and branch guards and the scope check for claimed task lanes.

The cases live in `test_atomic_task_lanes.py`, which is too slow to run at every commit. This file
offers them under the name that the commit gate runs, so it picks up new ones by itself.
"""
# covers: skills/git-workflow/scripts/task_lane_registry.py
# covers: skills/git-workflow/scripts/worktree-session.py
from __future__ import annotations

import test_atomic_task_lanes as cases

# Everything else in the module is a fixture or helper of the selected cases.
globals().update({name: value for name, value in vars(cases).items() if not name.startswith("__")
                  and (not name.startswith("test_") or "guard" in name or "overlap" in name)})
