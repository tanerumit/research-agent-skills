"""Opt-in Git hook guard against Claude/Codex attribution in a repository's history.

A project opts in through `.git-workflow.yml`:

    attribution_guard: strict       # off (default) | attribution | strict

`attribution` blocks assistant co-author/session trailers, session or product links,
"Generated with" footers, the robot footer, and assistant author/committer/tagger
identities. `strict` also blocks any message mention of Claude, Anthropic, Codex,
OpenAI, ChatGPT or GPT-n (including paths such as CLAUDE.md or .codex/). Copilot is
never blocked. Identities are matched narrowly, so a human named Claude may commit.

Commands:

    install            wire the configured level into the effective hooks directory
                       (core.hooksPath, else .git/hooks); removes the wiring when off
    check              exit 1 when the installed wiring differs from the configuration
    commit-msg FILE    hook mode: one message plus the pending author/committer
    pre-push           hook mode: every outgoing commit and annotated tag (stdin)
    scan REV...        report matches in existing history

Run `install` once per clone, through the user-scope skill link, with the interpreter
the hooks should use; rerun it after changing the level or replacing the hooks:

    python ~/.agents/skills/git-workflow/scripts/attribution_guard.py install

Hook modes use only the standard library and decode all text as UTF-8, so they run
under `python -I`.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

LEVELS = ("off", "attribution", "strict")
CONFIG_KEY = "attribution_guard"
BEGIN = "# >>> attribution-guard (managed by git-workflow attribution_guard.py install)"
END = "# <<< attribution-guard"

_TOOLS = r"(?:anthropic|openai|codex|chatgpt|claude[ -]?(?:code|opus|sonnet|haiku|fable|\d))"
ATTRIBUTION_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "assistant co-author/attribution trailer",
        re.compile(rf"^[\w-]*-by:[^\n]*{_TOOLS}", re.I | re.M),
    ),
    (
        "assistant session trailer",
        re.compile(r"^(?:claude|codex|chatgpt|openai|anthropic)[\w-]*:", re.I | re.M),
    ),
    (
        "assistant session or product link",
        re.compile(r"\b(?:claude\.ai|claude\.com|chatgpt\.com|chat\.openai\.com)/", re.I),
    ),
    ("assistant e-mail address", re.compile(r"@(?:anthropic|openai)\.com\b", re.I)),
    (
        "generated-by footer",
        re.compile(rf"generated (?:with|by|using)\b[^\n]*(?:{_TOOLS}|claude)", re.I),
    ),
    ("robot footer", re.compile("\N{ROBOT FACE}")),
)
MENTION_RULE = (
    "assistant tool mention",
    re.compile(r"\b(?:claude|anthropic|codex|openai|chatgpt|gpt-?\d)", re.I),
)
IDENTITY_RULE = re.compile(rf"{_TOOLS}|@(?:anthropic|openai)\.com\b", re.I)
_SCISSORS = re.compile(r"^# -+ >8 -+$", re.M)
_TEMPLATE_NOTE = re.compile(r"^#.*'#' will be ignored\b", re.M)
_ZERO = re.compile(r"0{40}")


@dataclass(frozen=True)
class Finding:
    where: str
    reason: str
    excerpt: str


def _git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True)
    if result.returncode:
        raise RuntimeError(
            f"git {' '.join(args[:2])} failed: "
            + result.stderr.decode("utf-8", errors="replace").strip()
        )
    return result.stdout.decode("utf-8", errors="replace")


# --- matching -----------------------------------------------------------------


def check_message(text: str, *, strict: bool) -> list[tuple[str, str]]:
    """Return (reason, matched line) pairs for each rule the message trips."""
    rules = ATTRIBUTION_RULES + ((MENTION_RULE,) if strict else ())
    hits = []
    for reason, rule in rules:
        match = rule.search(text)
        if match:
            start = text.rfind("\n", 0, match.start()) + 1
            end = text.find("\n", match.end())
            hits.append((reason, text[start : end if end != -1 else None].strip()))
    return hits


def check_identity(label: str, ident: str) -> list[tuple[str, str]]:
    return [(f"assistant {label} identity", ident)] if IDENTITY_RULE.search(ident) else []


def strip_commit_template(text: str) -> str:
    """Drop the `commit -v` diff and comment lines, as Git does after an editor."""
    scissors = _SCISSORS.search(text)
    if scissors:
        text = text[: scissors.start()]
    return "\n".join(line for line in text.splitlines() if not line.startswith("#"))


def commit_msg(path: Path, *, strict: bool) -> list[Finding]:
    message = path.read_text(encoding="utf-8", errors="replace")
    # Git sets GIT_EDITOR=: for hooks when no editor opens; it then keeps `#` lines. A
    # caller may skip the editor with the same value; then the text holds Git's template.
    if os.environ.get("GIT_EDITOR") != ":" or _TEMPLATE_NOTE.search(message):
        message = strip_commit_template(message)
    hits = check_message(message, strict=strict)
    for label, var in (("author", "GIT_AUTHOR_IDENT"), ("committer", "GIT_COMMITTER_IDENT")):
        ident = re.sub(r" \d+ [+-]\d{4}$", "", _git("var", var).strip())
        hits += check_identity(label, ident)
    return [Finding("this commit", reason, excerpt) for reason, excerpt in hits]


def _commits(revs: Iterable[str]) -> Iterator[tuple[str, str, str, str]]:
    out = _git("log", "--format=%H%x1f%an <%ae>%x1f%cn <%ce>%x1f%B%x1e", *revs)
    for record in out.split("\x1e"):
        record = record.strip("\n")
        if record:
            sha, author, committer, message = record.split("\x1f", 3)
            yield sha, author, committer, message


def scan(revs: Iterable[str], *, strict: bool) -> list[Finding]:
    findings = []
    for sha, author, committer, message in _commits(revs):
        subject = message.splitlines()[0] if message else ""
        hits = check_message(message, strict=strict)
        hits += check_identity("author", author) + check_identity("committer", committer)
        where = f"{sha[:10]} {subject[:60]}"
        findings += [Finding(where, reason, excerpt) for reason, excerpt in hits]
    return findings


def pre_push(updates: str, *, strict: bool) -> list[Finding]:
    """Scan everything a push would publish; only the remote's own tip is trusted.

    Remote-tracking refs are deliberately not trusted: a fetched private remote
    would otherwise make its attributed commits look already published.
    """
    findings = []
    for line in updates.splitlines():
        if not line.strip():
            continue
        local_ref, local_oid, _remote_ref, remote_oid = line.split()
        if _ZERO.fullmatch(local_oid):
            continue  # deletion
        revs = [local_oid]
        known = subprocess.run(["git", "cat-file", "-e", remote_oid], capture_output=True)
        if not _ZERO.fullmatch(remote_oid) and known.returncode == 0:
            revs.append("^" + remote_oid)
        findings += scan(revs, strict=strict)
        if _git("cat-file", "-t", local_oid).strip() == "tag":
            header, _, body = _git("cat-file", "tag", local_oid).partition("\n\n")
            tagger = next((h[7:] for h in header.splitlines() if h.startswith("tagger ")), "")
            hits = check_message(body, strict=strict) + check_identity("tagger", tagger)
            findings += [Finding(local_ref, reason, excerpt) for reason, excerpt in hits]
    return findings


# --- installation -------------------------------------------------------------


def configured_level(repo: Path) -> str:
    """Read the top-level `attribution_guard:` scalar without a YAML dependency."""
    path = repo / ".git-workflow.yml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    match = re.search(rf"^{CONFIG_KEY}:[ \t]*([^\s#]*)", text, re.M)
    level = (match.group(1).strip("'\"") if match else "") or "off"
    if level not in LEVELS:
        raise ValueError(f"{CONFIG_KEY} must be one of: {', '.join(LEVELS)} (got {level!r})")
    return level


def hooks_dir(repo: Path) -> Path:
    found = subprocess.run(
        ["git", "-C", str(repo), "config", "--type=path", "core.hooksPath"], capture_output=True
    )
    configured = found.stdout.decode("utf-8", errors="replace").strip()
    if found.returncode == 0 and configured:
        path = Path(configured)
        return path if path.is_absolute() else repo / path
    common = _git("-C", str(repo), "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common.strip()) / "hooks"


def script_path() -> str:
    """Prefer the user-scope skill link, which survives checkout moves."""
    here = Path(__file__).absolute()
    linked = Path.home() / ".agents" / "skills" / "git-workflow" / "scripts" / here.name
    try:
        if linked.exists() and os.path.samefile(linked, here):
            return linked.as_posix()
    except OSError:
        pass
    return here.as_posix()


def blocks(python: str, script: str, level: str) -> dict[str, str]:
    call = f'"{python}" -I -B "{script}"'
    flag = f"--level {level}"
    # The explicit exit keeps a refusal binding in a hook that runs without `set -e`.
    # Capture the push list once so later readers of stdin (another guard in the
    # same hook) still receive it; empty input must stay empty, not a blank line.
    pre_push_block = "\n".join(
        [
            BEGIN,
            "attribution_updates=$(cat)",
            'if [ -n "$attribution_updates" ]; then',
            f"    printf '%s\\n' \"$attribution_updates\" | {call} pre-push {flag} || exit 1",
            "    exec 0<<ATTRIBUTION_UPDATES",
            "$attribution_updates",
            "ATTRIBUTION_UPDATES",
            "else",
            "    exec 0</dev/null",
            "fi",
            END,
        ]
    )
    return {
        "commit-msg": f'{BEGIN}\n{call} commit-msg "$1" {flag} || exit 1\n{END}',
        "pre-push": pre_push_block,
    }


def patched(original: str, block: str | None, hook: str, *, chain: bool) -> str:
    """Insert, replace or (block=None) remove the managed block after `set -e`.

    With `chain`, a newly created hook hands over to the repository's own `.githooks`.
    """
    if BEGIN in original:
        head, rest = original.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        if block is None:
            return head.rstrip("\n") + "\n" + tail.lstrip("\n")
        return head + block + tail
    if block is None:
        return original
    if not original:
        own = f'\nif test -f .githooks/{hook}; then\n    exec sh .githooks/{hook} "$@"\nfi\n'
        return "#!/bin/sh\nset -e\n" + block + "\n" + (own if chain else "")
    if not re.match(r"#!.*\b(?:ba|da|k|z)?sh\b", original):
        raise ValueError(f"{hook}: not a shell script; add the guard by hand")
    if "\nset -e\n" in original:
        return original.replace("\nset -e\n", "\nset -e\n" + block + "\n", 1)
    first, _, rest = original.partition("\n")
    return first + "\n" + block + "\n" + rest


def plan(repo: Path) -> tuple[Path, str, dict[str, tuple[str, str]]]:
    """Return the hooks directory, level, and {hook: (current, desired)}."""
    repo = Path(_git("-C", str(repo), "rev-parse", "--show-toplevel").strip())
    level = configured_level(repo)
    target = hooks_dir(repo)
    desired = blocks(Path(sys.executable).resolve().as_posix(), script_path(), level)
    # A hook already in a checkout's own .githooks would hand over to itself, forever.
    chain = not (target.name == ".githooks" and (target.parent / ".git").exists())
    changes = {}
    for hook, block in desired.items():
        path = target / hook
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if level == "off" and BEGIN not in current:
            continue
        wanted = patched(current, None if level == "off" else block, hook, chain=chain)
        changes[hook] = (current, wanted)
    return target, level, changes


def install(repo: Path, *, check_only: bool) -> int:
    target, level, changes = plan(repo)
    stale = [hook for hook, (current, desired) in changes.items() if current != desired]
    if check_only:
        state = "stale: " + ", ".join(stale) if stale else "current"
        print(f"attribution guard ({level}) in {target}: {state}")
        return 1 if stale else 0
    for hook in stale:
        path = target / hook
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(changes[hook][1].encode("utf-8"))
        os.chmod(path, 0o755)
    action = ("removed from " if level == "off" else "updated ") + ", ".join(stale)
    print(f"attribution guard ({level}) in {target}: " + (action if stale else "already current"))
    return 0


# --- command line -------------------------------------------------------------


def _report(findings: list[Finding], *, blocking: bool) -> None:
    for f in dict.fromkeys(findings):
        print(f"  {f.where}: {f.reason}: {f.excerpt[:100]}", file=sys.stderr)
    if blocking:
        print(
            "\nattribution guard: BLOCKED. Remove the assistant mention, trailer, link,\n"
            "footer or identity above (e.g. `git commit --amend`), then retry.\n"
            "Copilot attribution is allowed. Do not bypass with --no-verify.",
            file=sys.stderr,
        )


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["install", "check", "commit-msg", "pre-push", "scan"])
    parser.add_argument("args", nargs="*")
    parser.add_argument("--level", choices=LEVELS[1:], default="strict")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    # Revision arguments to `scan` may look like options (`--remotes=origin`).
    ns, extra = parser.parse_known_args(argv)
    if extra and ns.command != "scan":
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    ns.args += extra
    strict = ns.level == "strict"
    try:
        if ns.command in {"install", "check"}:
            return install(ns.repo, check_only=ns.command == "check")
        if ns.command == "commit-msg":
            findings = commit_msg(Path(ns.args[0]), strict=strict)
        elif ns.command == "pre-push":
            data = sys.stdin.buffer.read().decode("utf-8", errors="replace")
            findings = pre_push(data, strict=strict)
        else:
            findings = scan(ns.args, strict=strict)
            _report(findings, blocking=False)
            print(f"{len({f.where for f in findings})} commit(s) flagged", file=sys.stderr)
            return 1 if findings else 0
    except (OSError, RuntimeError, ValueError, IndexError) as exc:
        print(f"attribution guard: cannot verify ({exc}); refusing.", file=sys.stderr)
        return 1
    if findings:
        print(f"attribution guard ({ns.command}):", file=sys.stderr)
        _report(findings, blocking=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
