"""Durable IDs survive checkout rollback and reject unsafe initialization."""
# covers: skills/todo-board/todoboard/storage.py
from pathlib import Path

import pytest

from todoboard import board, lifecycle, paths, persistent, records, storage
from .conftest import commit_all


@pytest.fixture
def adopted(board_repo: Path) -> Path:
    root = board_repo
    trunk = storage.git(root, "symbolic-ref", "--short", "HEAD")
    (root / ".git-workflow.yml").write_text(f"trunk: {trunk}\nworktree_policy: always\n", encoding="utf-8")
    (root / "dev/tasks/.board.yml").write_text(
        "schema_version: 2\nnext_sequence: 999\n", encoding="utf-8")
    commit_all(root)
    storage.state_dir(root).mkdir()
    with storage.locked(root):
        storage.initialize_fence(root, new_clone=True, reason="test fresh clone")
    return root


def test_burned_reservation_survives_tracked_floor_rollback(adopted: Path) -> None:
    state = adopted / "dev/tasks/.board.yml"
    before = state.read_bytes()
    with storage.locked(adopted):
        assert storage.reserve(adopted, set()) == ("t999", 999)
    state.write_bytes(before)
    with storage.locked(adopted):
        assert storage.reserve(adopted, {"t1000"}) == ("t1001", 1001)
    assert storage.read_fence(adopted)["next_sequence"] == 1002


@pytest.mark.parametrize("names", ["", "tools", "[1]", "['two words']"])
def test_malformed_board_names_are_refused(adopted: Path, names: str) -> None:
    state = adopted / "dev/tasks/.board.yml"
    state.write_text(f"{state.read_text(encoding='utf-8')}names: {names}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid board names"):
        storage.metadata(adopted)


def test_reservation_keeps_the_board_names(adopted: Path) -> None:
    state = adopted / "dev/tasks/.board.yml"
    state.write_text(state.read_text(encoding="utf-8") + "names: [tools]\n", encoding="utf-8")
    with storage.locked(adopted):
        storage.reserve(adopted, set())
    assert storage.metadata(adopted) == {"schema_version": 2, "next_sequence": 1000, "names": ["tools"]}


def test_missing_fence_does_not_silently_reinitialize(adopted: Path) -> None:
    storage.fence_path(adopted).unlink()
    with storage.locked(adopted):
        with pytest.raises(ValueError, match="explicit initialization"):
            storage.reserve(adopted, set())
        with pytest.raises(ValueError, match="assertion"):
            storage.initialize_fence(adopted, new_clone=False, reason="lost fence")


def test_new_clone_refuses_ignored_task_material(adopted: Path) -> None:
    storage.fence_path(adopted).unlink()
    (adopted / ".git/info/exclude").write_text("dev/tasks/scratch/\n", encoding="utf-8")
    scratch = adopted / "dev/tasks/scratch"
    scratch.mkdir()
    (scratch / "evidence.txt").write_text("retained", encoding="utf-8")
    with storage.locked(adopted):
        with pytest.raises(ValueError, match="clean board"):
            storage.initialize_fence(adopted, new_clone=True, reason="asserted")
    assert (scratch / "evidence.txt").read_text() == "retained"


def test_commit_before_use_and_progress_edits(adopted: Path) -> None:
    with storage.locked(adopted):
        identifier, sequence = storage.reserve(adopted, set())
    note = adopted / f"dev/tasks/{identifier}-sample.md"
    note.write_text(lifecycle.compose({"title": "Sample", "type": "todo-item",
                                      "sequence": sequence, "status": "backlog"}, "Evidence", []),
                    encoding="utf-8")
    with pytest.raises(ValueError):
        storage.require_committed(adopted, note)
    commit_all(adopted)
    note.write_text(note.read_text() + "\nProgress\n", encoding="utf-8")
    storage.require_committed(adopted, note)


def test_long_held_lock_cannot_be_stolen(adopted: Path) -> None:
    with storage.locked(adopted):
        with pytest.raises(board.ReservationLockTimeout):
            with storage.locked(adopted, timeout=0.05):
                pytest.fail("must not acquire a held lock")
    with storage.locked(adopted, timeout=0.05):
        assert storage.read_fence(adopted)["next_sequence"] == 999


def test_allocation_failure_after_fence_advance_burns_id(adopted: Path, monkeypatch) -> None:
    original = storage.atomic_write

    def fail_metadata(path: Path, text: str) -> None:
        if path.name == ".board.yml":
            raise OSError("simulated write failure")
        original(path, text)

    with storage.locked(adopted):
        with monkeypatch.context() as patch:
            patch.setattr(storage, "atomic_write", fail_metadata)
            with pytest.raises(OSError, match="simulated"):
                storage.reserve(adopted, set())
        assert storage.reserve(adopted, set()) == ("t1000", 1000)


def test_wrong_primary_branch_refuses(adopted: Path) -> None:
    storage.git(adopted, "switch", "-c", "wrong")
    with pytest.raises(ValueError, match="configured trunk"):
        with storage.locked(adopted):
            pytest.fail("wrong branch cannot mutate")


def test_concurrent_primary_development_keeps_allocation_and_trunk_guards(adopted: Path) -> None:
    config = adopted / ".git-workflow.yml"
    config.write_text(config.read_text().replace("always", "concurrent"), encoding="utf-8")
    (adopted / "source.py").write_text("# unfinished primary development\n", encoding="utf-8")
    with storage.locked(adopted):
        assert storage.reserve(adopted, set()) == ("t999", 999)
    config.write_text(config.read_text().replace("concurrent", "none"), encoding="utf-8")
    with pytest.raises(ValueError, match="worktree_policy"):
        with storage.locked(adopted):
            pytest.fail("non-isolated parallel writers cannot mutate")



@pytest.mark.parametrize("board_directory", ["99-system/dev", "99-system"])
def test_moved_board_preserves_allocations_and_discovery(adopted: Path, board_directory: str) -> None:
    previous = adopted / "dev"
    moved = adopted / board_directory
    moved.parent.mkdir(exist_ok=True)
    assert previous.resolve() == previous and moved.resolve() == moved
    storage.git(adopted, "mv", previous.relative_to(adopted).as_posix(), moved.relative_to(adopted).as_posix())
    commit_all(adopted)

    found = paths.resolve(start=moved / "tasks")
    assert found.root == adopted
    assert found.tasks == moved / "tasks"
    with storage.locked(adopted):
        assert storage.read_fence(adopted)["next_sequence"] == 999
        note = records.create(adopted, "Track an idea", idea="Test the migrated board")
        assert note.parent == found.tasks / "t999"
        assert storage.metadata(adopted)["next_sequence"] == 1000
        assert persistent.render_work(adopted, force=True)
    assert f"{board_directory}/tasks/" in found.todo.read_text(encoding="utf-8")
    assert "tasks/t999/" in found.todo.read_text(encoding="utf-8")
    assert not previous.exists()
