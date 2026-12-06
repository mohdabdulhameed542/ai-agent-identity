import argparse
from pathlib import Path

from agentid.resource_server import ResourceServer

LOOPBACK = "127.0.0.1"


class Arguments(argparse.Namespace):
    issuer: str
    jwks_file: Path | None
    jwks_url: str | None
    port: int


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the loopback resource server.")
    parser.add_argument("--issuer", required=True, help="Expected issuer claim.")
    keys = parser.add_mutually_exclusive_group(required=True)
    keys.add_argument("--jwks-file", type=Path, help="Path to a public JWKS file.")
    keys.add_argument("--jwks-url", help="HTTPS URL of a public JWKS.")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(namespace=Arguments())
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    jwks = args.jwks_file if args.jwks_file is not None else args.jwks_url
    assert jwks is not None
    with ResourceServer(
        (LOOPBACK, args.port),
        resource_uri=f"http://{LOOPBACK}:{args.port}",
        issuer=args.issuer,
        jwks=jwks,
    ) as server:
        print(f"Listening at {server.resource_uri}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
