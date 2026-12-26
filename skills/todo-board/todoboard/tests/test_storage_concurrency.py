"""Allocation from independent worktrees and lock release after process death."""
# covers: skills/todo-board/todoboard/storage.py
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

from todoboard import projection, records, storage
from .test_records import initialize

BUNDLE = Path(__file__).resolve().parents[2]
BOOTSTRAP = "import sys; sys.path.insert(0, sys.argv.pop(1)); from todoboard.cli import main; sys.exit(main())"


def test_independent_worktrees_allocate_one_sequence(board_repo: Path) -> None:
    initialize(board_repo)
    targets = []
    for number in range(2):
        target = board_repo.parent / f"allocator-{number}"
        storage.git(board_repo, "worktree", "add", "--no-checkout", "-b", f"allocator-{number}", str(target))
        projection.prepare(board_repo, target)
        targets.append(target)

    def capture(number: int):
        result = subprocess.run([sys.executable, "-c", BOOTSTRAP, str(BUNDLE), "--root",
                                 str(targets[number % 2]), "add", f"Idea {number}", 
                                 "--idea", "Useful", "--json"], capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)["id"]

    with ThreadPoolExecutor(max_workers=4) as executor:
        identifiers = list(executor.map(capture, range(4)))
    assert set(identifiers) == {"t001", "t002", "t003", "t004"}
    assert len(records.load(board_repo / "dev/tasks")) == 4
    assert storage.read_fence(board_repo)["next_sequence"] == 5
    assert all(not storage.git(target, "status", "--porcelain") for target in targets)


def test_killed_holder_releases_kernel_lock(board_repo: Path) -> None:
    initialize(board_repo)
    code = ("import sys,time; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
            "from todoboard import storage; "
            "lock=storage.locked(Path(sys.argv[2])); lock.__enter__(); "
            "print('locked',flush=True); time.sleep(30)")
    process = subprocess.Popen([sys.executable, "-c", code, str(BUNDLE), str(board_repo)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert process.stdout.readline().strip() == "locked"
    finally:
        process.terminate()
        process.wait(timeout=10)
    with storage.locked(board_repo, timeout=1):
        assert storage.reserve(board_repo, set()) == ("t001", 1)
