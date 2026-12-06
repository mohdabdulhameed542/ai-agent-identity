import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from jwt.exceptions import InvalidTokenError

from agentid.tokens import TokenVerifier

METADATA_PATH = "/.well-known/oauth-protected-resource"
TOOL_SCOPES = {
    "/tools/status": "status:read",
    "/tools/report": "report:read",
}


class ResourceServer(ThreadingHTTPServer):
    """Serve discovery metadata and two local, scope-protected tools."""

    def __init__(
        self,
        address: tuple[str, int],
        *,
        resource_uri: str,
        issuer: str,
        jwks: Path | str,
    ) -> None:
        resource = urlsplit(resource_uri)
        if (
            resource.scheme not in {"http", "https"}
            or not resource.hostname
            or resource.username is not None
            or resource.query
            or resource.fragment
            or not resource_uri.isascii()
            or any(
                char.isspace() or not char.isprintable() or char in '"\\'
                for char in resource_uri
            )
        ):
            raise ValueError("Expected an absolute HTTP or HTTPS resource URI")
        self.resource_uri = resource_uri
        self.issuer = issuer
        self.metadata_url = f"{resource.scheme}://{resource.netloc}{METADATA_PATH}"
        self.verifier = TokenVerifier(issuer=issuer, audience=resource_uri, jwks=jwks)
        super().__init__(address, ResourceHandler)


class ResourceHandler(BaseHTTPRequestHandler):
    server: ResourceServer

    def do_GET(self) -> None:
        if self.path != METADATA_PATH:
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        self._json(
            HTTPStatus.OK,
            {
                "resource": self.server.resource_uri,
                "authorization_servers": [self.server.issuer],
                "scopes_supported": sorted(set(TOOL_SCOPES.values())),
                "bearer_methods_supported": ["header"],
            },
        )

    def do_POST(self) -> None:
        required_scope = TOOL_SCOPES.get(self.path)
        if required_scope is None:
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return

        headers = self.headers.get_all("Authorization", [])
        if not headers:
            self._challenge(HTTPStatus.UNAUTHORIZED)
            return
        scheme, _, token = headers[0].partition(" ")
        if len(headers) != 1 or scheme.lower() != "bearer" or not token:
            self._challenge(HTTPStatus.UNAUTHORIZED, error="invalid_token")
            return
        try:
            scopes = self.server.verifier.verify(token)
        except InvalidTokenError:
            self._challenge(HTTPStatus.UNAUTHORIZED, error="invalid_token")
            return
        if required_scope not in scopes:
            self._challenge(
                HTTPStatus.FORBIDDEN,
                error="insufficient_scope",
                scope=required_scope,
            )
            return

        self._json(HTTPStatus.OK, {"tool": self.path.removeprefix("/tools/")})

    def _challenge(
        self,
        status: HTTPStatus,
        *,
        error: str | None = None,
        scope: str | None = None,
    ) -> None:
        parameters = [f'resource_metadata="{self.server.metadata_url}"']
        if error is not None:
            parameters.append(f'error="{error}"')
        if scope is not None:
            parameters.append(f'scope="{scope}"')
        self._json(
            status,
            {"error": error or "unauthorized"},
            challenge="Bearer " + ", ".join(parameters),
        )

    def _json(
        self,
        status: HTTPStatus,
        payload: dict[str, object],
        *,
        challenge: str | None = None,
    ) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if challenge is not None:
            self.send_header("WWW-Authenticate", challenge)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        # Keep request data, including any misplaced credentials, out of sample logs.
        return
