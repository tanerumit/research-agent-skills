"""Adoption preserves old notes and never treats a used clone as fresh."""
# covers: skills/todo-board/todoboard/adoption.py
from pathlib import Path

import pytest

from todoboard import adoption, lifecycle, storage
from .conftest import commit_all


@pytest.mark.parametrize("posture", ["always", "concurrent"])
def test_adoption_preserves_legacy_and_inventories_deleted_short_ids(board_repo: Path, posture: str) -> None:
    root = board_repo
    trunk = storage.git(root, "symbolic-ref", "--short", "HEAD")
    (root / ".git-workflow.yml").write_text(
        f"trunk: {trunk}\nworktree_policy: {posture}\n", encoding="utf-8")
    old = root / "dev/tasks/t2610232137-legacy.md"
    old.write_text(lifecycle.compose({"type": "todo-item", "title": "Legacy", "status": "backlog"},
                                    "Existing evidence", []), encoding="utf-8")
    deleted = root / "dev/tasks/t941-removed.md"
    deleted.write_bytes(old.read_bytes())
    commit_all(root)
    deleted.unlink()
    commit_all(root)
    before = old.read_bytes()
    evidence = root / "projection-evidence.md"
    evidence.write_text("Reviewed fixture", encoding="utf-8")
    report = adoption.apply(root, reason="Owner-approved cutover", evidence=evidence)
    assert report["next_sequence"] == 942
    assert storage.read_fence(root)["next_sequence"] == 942
    assert old.read_bytes() == before
    assert (root / "dev/LOG.md").exists()
    with pytest.raises(ValueError, match="already adopted"):
        adoption.apply(root, reason="Again", evidence=evidence)
