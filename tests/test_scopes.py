import pytest

from agentid.scopes import narrow_scopes

TOOL_SCOPES = {
    "status": ("status:read",),
    "report": ("status:read", "report:read"),
    "archive": ("report:write",),
    "help": (),
}


def test_deduplicates_and_excludes_unneeded_scopes() -> None:
    assert narrow_scopes(iter(["report", "status", "report"]), TOOL_SCOPES) == {
        "status:read",
        "report:read",
    }


def test_empty_task_needs_no_scopes() -> None:
    assert narrow_scopes([], TOOL_SCOPES) == frozenset()


def test_known_tool_can_require_no_scopes() -> None:
    assert narrow_scopes(["help"], TOOL_SCOPES) == frozenset()


def test_unknown_tool_is_refused() -> None:
    with pytest.raises(ValueError, match="Unknown tool: delete"):
        narrow_scopes(["status", "delete"], TOOL_SCOPES)
