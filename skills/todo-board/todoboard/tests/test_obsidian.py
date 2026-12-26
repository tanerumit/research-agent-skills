"""The generated Base admits canonical notes and shares the CLI's view states."""
# covers: skills/todo-board/todoboard/obsidian.py
import json
import re

from todoboard import obsidian, records


def test_base_discovery_and_views_exclude_supporting_material() -> None:
    config = obsidian.document()
    expression = config["filters"]["and"][1]
    pattern = expression[1:expression.rindex("/.matches")].replace(r"\/", "/")
    for path in ("dev/tasks/t943/t943-search.md", "dev/tasks/t1000/t1000-search.md",
                 "dev/tasks/t2610232137-old.md"):
        assert re.fullmatch(pattern, path)
    for path in ("dev/tasks/t943/evidence.md", "dev/tasks/t943/t944-wrong.md",
                 "dev/tasks/t943/sub/t943-copy.md", "elsewhere/t943-copy.md"):
        assert not re.fullmatch(pattern, path)
    assert [view["name"].lower() for view in config["views"]] == list(records.VIEWS)
    for view in config["views"]:
        assert json.loads(view["filters"].split(".contains", 1)[0]) == list(records.VIEW_STATES[view["name"].lower()])
        assert {entry["property"] for entry in view["sort"]} >= {"formula.sequence", "formula.created"}
