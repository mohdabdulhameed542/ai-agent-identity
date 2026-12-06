import argparse

from agentid.scopes import narrow_scopes

TOOL_SCOPES = {
    "status": ("status:read",),
    "report": ("status:read", "report:read"),
    "archive": ("report:write",),
}


class Arguments(argparse.Namespace):
    tools: list[str]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Print the scopes needed by the named tools."
    )
    parser.add_argument("tools", nargs="+")
    args = parser.parse_args(namespace=Arguments())
    try:
        scopes = narrow_scopes(args.tools, TOOL_SCOPES)
    except ValueError as exc:
        parser.error(str(exc))
    print(" ".join(sorted(scopes)))


if __name__ == "__main__":
    main()
