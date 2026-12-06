from collections.abc import Collection, Iterable, Mapping


def narrow_scopes(
    tools: Iterable[str],
    tool_scopes: Mapping[str, Collection[str]],
) -> frozenset[str]:
    """Return the union of required scopes or fail on an undeclared tool."""
    scopes: set[str] = set()
    for tool in tools:
        if tool not in tool_scopes:
            raise ValueError(f"Unknown tool: {tool}")
        scopes.update(tool_scopes[tool])
    return frozenset(scopes)
