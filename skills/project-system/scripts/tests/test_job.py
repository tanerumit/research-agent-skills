# covers: skills/project-system/scripts/job.py
"""Job-folder rotation, ownership refusals and Git placement for the taskless job helper."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "job.py"
SKILLS = SCRIPT.parents[2]


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BOARD_DIRS = load(SKILLS / "todo-board/todoboard/paths.py", "job_test_board_paths").BOARD_DIRS


def run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), "--cwd", str(repo), "--json", *args],
                          capture_output=True, text=True, encoding="utf-8", check=False)


@pytest.fixture(params=["master", "main"])
def trunk(request: pytest.FixtureRequest) -> str:
    """`master` comes from `trunk:`; `main` from the fallback with no configuration."""
    return request.param


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, trunk: str) -> Path:
    monkeypatch.delenv("HC_TERMINAL_ID", raising=False)
    for name in [key for key in os.environ if key.startswith("GIT_")]:
        monkeypatch.delenv(name)  # a commit hook's GIT_INDEX_FILE would point at the host index
    root = tmp_path / "repo"
    root.mkdir()
    if trunk == "master":
        (root / ".git-workflow.yml").write_text("trunk: master\n", encoding="utf-8")
    for args in (["init", "-q", "-b", trunk], ["config", "user.email", "t@example.invalid"],
                 ["config", "user.name", "t"], ["add", "-A"], ["commit", "-q", "--allow-empty", "-m", "init"]):
        subprocess.run(["git", "-C", str(root), *args], check=True)
    return root


def test_start_rotates_one_previous_job_and_keeps_git_in_place(repo: Path, trunk: str) -> None:
    first = run(repo, "start", "first job")
    assert first.returncode == 0, first.stderr
    report = json.loads(first.stdout)
    assert report["git"] == "stayed" and report["branch"] == trunk
    assert report["exclude_added"] is True
    job = repo / ".tmp/job"
    (job / "a.png").write_text("1", encoding="utf-8")
    ended = run(repo, "end")
    assert ended.returncode == 0
    assert json.loads(ended.stdout)["landing"] is None  # the resolved trunk needs no landing hint

    assert run(repo, "start", "second").returncode == 0
    assert (job / "previous/a.png").exists() and not (job / "a.png").exists()
    (job / "b.html").write_text("2", encoding="utf-8")
    run(repo, "end")

    assert run(repo, "start", "third").returncode == 0
    assert (job / "previous/b.html").exists() and not (job / "previous/a.png").exists()
    assert json.loads((job / ".job.json").read_text(encoding="utf-8"))["job"] == "third"
    assert subprocess.run(["git", "-C", str(repo), "status", "--porcelain"],
                          capture_output=True, text=True, check=True).stdout == ""


def test_same_purpose_continues_without_rotating(repo: Path) -> None:
    run(repo, "start", "preview tweak")
    (repo / ".tmp/job/page.html").write_text("v1", encoding="utf-8")
    again = run(repo, "start", "Preview tweak")
    assert again.returncode == 0 and json.loads(again.stdout)["git"] == "continued job"
    assert (repo / ".tmp/job/page.html").exists()
    assert not (repo / ".tmp/job/previous").exists()


def test_recent_job_of_unknown_owner_is_refused_without_force(repo: Path) -> None:
    job = repo / ".tmp/job"
    job.mkdir(parents=True)
    (job / "keep.txt").write_text("x", encoding="utf-8")
    (job / ".job.json").write_text(json.dumps({"job": "other", "started_ts": time.time()}),
                                   encoding="utf-8")
    refused = run(repo, "start", "mine")
    assert refused.returncode == 1 and "--force" in refused.stderr
    assert (job / "keep.txt").exists()
    assert run(repo, "start", "mine", "--force").returncode == 0
    assert (job / "previous/keep.txt").exists()


def test_old_unended_job_counts_as_stale(repo: Path) -> None:
    job = repo / ".tmp/job"
    job.mkdir(parents=True)
    (job / ".job.json").write_text(json.dumps({"job": "old", "started_ts": time.time() - 13 * 3600}),
                                   encoding="utf-8")
    assert run(repo, "start", "new").returncode == 0


def test_new_job_cache_lifecycle(repo: Path) -> None:
    pytest.importorskip("psutil")
    assert run(repo, "start", "first").returncode == 0
    cache = repo / ".tmp/cache/compiler"
    cache.mkdir(parents=True)
    artifact = cache / "generated"
    artifact.write_text("cached", encoding="utf-8")
    assert run(repo, "start", "first").returncode == 0
    assert run(repo, "start", "second", "--dry-run", "--force").returncode == 0
    assert artifact.is_file()
    assert run(repo, "end").returncode == 0
    report = json.loads(run(repo, "start", "second").stdout)
    assert report["cache"] == "cleared 1 cache units"
    assert not artifact.exists()


def test_cache_retains_active_worker_and_tracked_material(repo: Path) -> None:
    pytest.importorskip("psutil")
    assert run(repo, "start", "first").returncode == 0
    cache = repo / ".tmp/cache/tool"
    cache.mkdir(parents=True)
    artifact = cache / "valuable"
    artifact.write_text("keep", encoding="utf-8")
    with subprocess.Popen([sys.executable, "-c", "import sys; print('ready', flush=True); sys.stdin.read()"],
                          cwd=repo, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as worker:
        try:
            assert worker.stdout.readline().strip() == b"ready"
            assert run(repo, "end").returncode == 0
            report = json.loads(run(repo, "start", "second").stdout)
            assert "retained" in report["cache"] and artifact.exists()
        finally:
            worker.communicate(b"")
    subprocess.run(["git", "-C", str(repo), "add", "-f", "--", ".tmp/cache/tool/valuable"], check=True)
    assert run(repo, "end").returncode == 0
    report = json.loads(run(repo, "start", "third").stdout)
    assert "tracked" in report["cache"] and artifact.exists()


def test_cache_link_preserves_target(repo: Path) -> None:
    pytest.importorskip("psutil")
    assert run(repo, "start", "first").returncode == 0
    unit = repo / ".tmp/cache/tool"
    unit.mkdir(parents=True)
    evidence = repo / "evidence.txt"
    evidence.write_text("keep", encoding="utf-8")
    try:
        (unit / "link").symlink_to(evidence)
    except OSError:
        pytest.skip("symlink creation unavailable")
    assert run(repo, "end").returncode == 0
    report = json.loads(run(repo, "start", "new").stdout)
    assert "retained" in report["cache"]
    assert (unit / "link").is_symlink() and evidence.read_text(encoding="utf-8") == "keep"


@pytest.mark.parametrize("board", BOARD_DIRS)
def test_rotation_preserves_board_scratch_in_previous(repo: Path, board: str) -> None:
    (repo / board / "tasks/_completed/t063").mkdir(parents=True)
    job = repo / ".tmp/job"
    (job / "previous/t063-recheck").mkdir(parents=True)
    (job / "current").write_text("keep", encoding="utf-8")
    for args in (("start", "new", "--force"), ("end", "--clean")):
        result = run(repo, *args)
        assert result.returncode == 1 and "misplaced board scratch" in result.stderr
        assert (job / "current").exists()
        assert (job / "previous/t063-recheck").is_dir()


def read_only_file(folder: Path) -> Path:
    """Plant a read-only file, as Git writes its objects."""
    folder.mkdir(parents=True)
    stored = folder / "object"
    stored.write_text("x", encoding="utf-8")
    stored.chmod(0o444)
    return stored


def test_read_only_files_do_not_block_rotation_or_cleaning(repo: Path) -> None:
    job = repo / ".tmp/job"
    stored = read_only_file(job / "previous/clone")
    # Another hard link to the same file must keep its read-only attribute.
    outside = repo / "outside"
    os.link(stored, outside)
    (job / "current.txt").write_text("keep", encoding="utf-8")
    started = run(repo, "start", "next", "--force")
    assert started.returncode == 0, started.stderr
    assert (job / "previous/current.txt").exists() and not (job / "previous/clone").exists()
    assert not os.access(outside, os.W_OK)
    read_only_file(job / "clone")
    ended = run(repo, "end", "--clean")
    assert ended.returncode == 0, ended.stderr
    assert not job.exists()
    outside.chmod(0o644)


@pytest.mark.skipif(os.name != "nt", reason="Windows sharing modes")
def test_refused_rotation_keeps_the_previous_job(repo: Path) -> None:
    job = repo / ".tmp/job"
    (job / "previous").mkdir(parents=True)
    (job / "previous/report.html").write_text("not read yet", encoding="utf-8")
    held = job / "served.html"
    held.write_text("open", encoding="utf-8")
    with held.open("rb"):
        refused = run(repo, "start", "next", "--force")
    assert refused.returncode == 1 and "cannot rotate" in refused.stderr
    assert (job / "previous/report.html").exists() and held.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows sharing modes")
def test_cache_unit_with_an_open_file_is_kept_whole(repo: Path) -> None:
    pytest.importorskip("psutil")
    unit = repo / ".tmp/cache/tool"
    unit.mkdir(parents=True)
    for name in ("a", "z"):
        (unit / name).write_text("x", encoding="utf-8")
    # This test process is the helper's parent, which its process check leaves out.
    with (unit / "z").open("rb"):
        report = json.loads(run(repo, "start", "first").stdout)
    assert "retained busy" in report["cache"]
    assert sorted(path.name for path in unit.iterdir()) == ["a", "z"]


def test_new_job_leaves_another_live_agents_folder(
        repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """The caller's own open job in a session says nothing about who holds the primary's folder."""
    job = load(SCRIPT, "job_test_live_owner")
    config = repo / ".git-workflow.yml"
    text = config.read_text(encoding="utf-8") if config.exists() else ""
    config.write_text(text + "session_slots: [session-1]\n", encoding="utf-8")
    session = job.session_root(repo) / "session-1/.tmp/job"
    for folder, terminal in ((repo / ".tmp/job", "theirs"), (session, "mine")):
        folder.mkdir(parents=True)
        (folder / job.MARKER).write_text(json.dumps(
            {"job": terminal, "terminal": terminal, "started_ts": time.time()}), encoding="utf-8")
    (repo / ".tmp/job/work.txt").write_text("in progress", encoding="utf-8")
    monkeypatch.setenv("HC_TERMINAL_ID", "mine")
    monkeypatch.setattr(job, "terminal_live", lambda terminal: True)
    claims = []
    monkeypatch.setattr(job, "claim", lambda *args, **kwargs: claims.append(args) or (_ for _ in ()).throw(
        job.JobError("no free session")))
    assert job.main(["--cwd", str(repo), "start", "another job"]) == 1
    assert claims and "no free session" in capsys.readouterr().err
    assert (repo / ".tmp/job/work.txt").exists()


def test_misplaced_board_scratch_is_refused_before_a_session_is_claimed(
        repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    job = load(SCRIPT, "job_test_claim_order")
    config = repo / ".git-workflow.yml"
    text = config.read_text(encoding="utf-8") if config.exists() else ""
    config.write_text(text + "session_slots: [session-1]\n", encoding="utf-8")
    session = job.session_root(repo) / "session-1"
    (session / "dev/tasks/t063").mkdir(parents=True)
    (session / ".tmp/job/t063").mkdir(parents=True)
    claims = []

    def claim(cwd, slug, args, name, dry_run):
        claims.append(dry_run)
        return {"session": "session-1", "branch": f"chore/{slug}", "worktree": str(session)}

    monkeypatch.setattr(job, "claim", claim)
    assert job.main(["--cwd", str(repo), "start", "isolated", "--lane"]) == 1
    assert "misplaced board scratch" in capsys.readouterr().err
    assert claims == [True]  # only the dry run


def test_lane_needs_configured_sessions(repo: Path) -> None:
    result = run(repo, "start", "isolated", "--lane")
    assert result.returncode == 1 and "session_slots" in result.stderr
    assert not (repo / ".tmp/job").exists()


def test_end_clean_removes_the_folder(repo: Path) -> None:
    run(repo, "start", "quick")
    assert run(repo, "end", "--clean").returncode == 0
    assert not (repo / ".tmp/job").exists()
