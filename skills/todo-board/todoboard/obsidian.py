"""Generate optional Bases views from the canonical discovery and view contracts."""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from .paths import dev_directory

from . import records


def document(tasks_path: str = "dev/tasks") -> dict:
    """Use date/number sort keys rather than lexicographic sequence sorting."""
    identifier = records.IDENTIFIER
    tasks = re.escape(tasks_path)
    flat = rf"{tasks}/{identifier}-[a-z0-9][a-z0-9-]*\.md"
    nested = rf"{tasks}/(?:_completed/)?({identifier})/\1-[a-z0-9][a-z0-9-]*\.md"
    pattern = rf"^(?:{flat}|{nested})$".replace("/", r"\/")
    formulas = {
        "id": 'file.basename.split("-")[0]',
        "item": 'file.asLink(title)',
        "state": 'if(status.isEmpty() || status == "someday", "backlog", status)',
        "unranked": 'if(queue.isEmpty(), 1, 0)',
        "queue": 'if(queue.isEmpty(), 0, number(queue))',
        "waiting": 'if(waiting_on == "owner", 0, 1)',
        "sequence": 'if(sequence.isEmpty(), -1, number(sequence))',
        "created": 'if(created.isEmpty(), -1, number(date(created)))',
        "updated": 'if(updated.isEmpty(), -1, number(date(updated)))',
        "closed": 'if(closed_at.isEmpty(), -1, number(date(closed_at)))',
        "outcome": 'if(outcome == "shipped", "Done", outcome)',
    }
    views = []
    for name in records.VIEWS:
        sort = []
        if name == "work":
            sort = [("formula.unranked", "ASC"), ("formula.queue", "ASC"), ("formula.waiting", "ASC")]
        else:
            sort = [("formula.closed" if name == "closed" else "formula.updated", "DESC")]
        sort += [("formula.created", "DESC"), ("formula.sequence", "DESC"), ("formula.id", "ASC")]
        order = (["closed_at", "formula.id", "formula.item", "formula.outcome", "area"] if name == "closed"
                 else ["formula.state", "formula.id", "formula.item", "formula.outcome", "area"] if name == "all"
                 else ["queue", "formula.id", "formula.item", "area", "formula.state", "waiting_on", "waiting_for"])
        views.append({"type": "table", "name": name.title(),
                      "filters": f'{json.dumps(records.VIEW_STATES[name])}.contains(formula.state)',
                      "order": order, "sort": [{"property": field, "direction": direction} for field, direction in sort]})
    return {"filters": {"and": ['type == "todo-item"', f'/{pattern}/.matches(file.path)']},
            "formulas": formulas, "views": views}


def render(root: Path, *, force: bool = False) -> None:
    """Render only when opted in; Bases is derived and uses in-place file access."""
    path = dev_directory(root) / "TODO.base"
    if not force and not path.exists():
        return
    if path.is_symlink():
        raise ValueError("Canonical TODO.base cannot be a link")
    path.write_bytes(yaml.safe_dump(document((path.parent / "tasks").relative_to(root).as_posix()), sort_keys=False, allow_unicode=True).encode("utf-8"))
