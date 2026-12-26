"""Exercise the production projection and landing checks on real Git fixtures."""
# covers: skills/todo-board/todoboard/projection.py
# covers: skills/git-workflow/scripts/worktree-session.py
from pathlib import Path
import subprocess
import sys

import pytest

from todoboard import board, projection, records, storage
from .conftest import commit_all
from .test_records import initialize


def test_production_projection_and_safe_removal(board_repo: Path) -> None:
    initialize(board_repo)
    (board_repo / "dev/TODO.md").write_text("view", encoding="utf-8")
    (board_repo / "source.txt").write_text("code", encoding="utf-8")
    commit_all(board_repo)
    try:
        projection.preflight(board_repo)
    except OSError as exc:
        pytest.skip(f"symlink unavailable: {exc}")
    target = board_repo.parent / "projected"
    storage.git(board_repo, "worktree", "add", "--no-checkout", "-b", "feature", str(target))
    projection.prepare(board_repo, target)
    projection.prepare(board_repo, target)  # Reuse must accept tracked sparse task paths.
    assert (target / "source.txt").read_text() == "code"
    assert not (target / "dev/TODO.md").exists()
    evidence = target / "dev/tasks/evidence.txt"
    evidence.write_text("canonical", encoding="utf-8")
    storage.git(target, "add", "-A")
    assert not storage.git(target, "status", "--porcelain")
    projection.check_landing(board_repo, "feature", "feature")
    storage.git(board_repo, "worktree", "remove", str(target))
    assert (board_repo / "dev/tasks/evidence.txt").read_text() == "canonical"


def test_cleanly_mergeable_branch_board_delta_is_refused(board_repo: Path) -> None:
    initialize(board_repo)
    trunk = storage.git(board_repo, "symbolic-ref", "--short", "HEAD")
    storage.git(board_repo, "switch", "-c", "legacy-feature")
    (board_repo / "dev/TODO.md").write_text("branch board", encoding="utf-8")
    commit_all(board_repo)
    storage.git(board_repo, "switch", trunk)
    with pytest.raises(ValueError, match="canonical board paths"):
        projection.check_landing(board_repo, "legacy-feature")


@pytest.mark.parametrize("board_directory", ["dev", "99-system"])
def test_launcher_enforces_committed_identity_and_guarded_merge(
    board_repo: Path, board_directory: str,
) -> None:
    initialize(board_repo)
    if board_directory != "dev":
        storage.git(board_repo, "mv", "dev", board_directory)
        commit_all(board_repo)
    launcher = Path(__file__).resolve().parents[3] / "git-workflow/scripts/worktree-session.py"

    def run(*args: str):
        return subprocess.run([sys.executable, str(launcher), "--cwd", str(board_repo), *args],
                              capture_output=True, text=True, env=board.git_environment())

    with storage.locked(board_repo):
        note = records.create(board_repo, "Fixture", idea="Later")
    refused = run("create", "--task", "t001", "--type", "feat")
    assert refused.returncode != 0
    commit_all(board_repo)
    created = run("create", "--task", "t001", "--type", "feat")
    assert created.returncode == 0, created.stderr
    target = Path(created.stdout.strip().splitlines()[-1])
    assert (target / board_directory / "tasks").is_symlink()
    (target / "source.txt").write_text("implementation", encoding="utf-8")
    commit_all(target)
    before = note.read_bytes()
    unrelated = board_repo / "unrelated.txt"
    unrelated.write_text("preserve staged work", encoding="utf-8")
    storage.git(board_repo, "add", "unrelated.txt")
    staged = run("merge-guarded", "feat/t001")
    assert staged.returncode != 0 and "staged changes" in staged.stderr
    assert storage.git(board_repo, "diff", "--cached", "--name-only") == "unrelated.txt"
    storage.git(board_repo, "restore", "--staged", "unrelated.txt")
    landed = run("merge-guarded", "feat/t001")
    assert landed.returncode == 0, landed.stderr
    assert note.read_bytes() == before
    assert unrelated.read_text() == "preserve staged work"
