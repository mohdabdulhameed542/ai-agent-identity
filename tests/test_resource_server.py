import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from http.client import HTTPConnection
from threading import Thread
from typing import NamedTuple

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

from agentid.resource_server import ResourceServer

ISSUER = "https://issuer.example.com"
RESOURCE = "https://example.com"
METADATA = "/.well-known/oauth-protected-resource"
KID = "test-key"


class Response(NamedTuple):
    status: int
    headers: dict[str, str]
    body: object


@pytest.fixture(scope="module")
def signing_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(scope="module")
def other_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(scope="module")
def jwks_document(signing_key: rsa.RSAPrivateKey) -> str:
    key = RSAAlgorithm.to_jwk(signing_key.public_key(), as_dict=True)
    key.update({"kid": KID, "alg": "RS256", "use": "sig"})
    return json.dumps({"keys": [key]})


@pytest.fixture(scope="module")
def server(
    jwks_document: str, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[ResourceServer]:
    jwks = tmp_path_factory.mktemp("jwks") / "jwks.json"
    jwks.write_text(jwks_document, encoding="utf-8")
    with ResourceServer(
        ("127.0.0.1", 0), resource_uri=RESOURCE, issuer=ISSUER, jwks=jwks
    ) as resource_server:
        thread = Thread(target=resource_server.serve_forever, daemon=True)
        thread.start()
        try:
            yield resource_server
        finally:
            resource_server.shutdown()
            thread.join(timeout=5)
            assert not thread.is_alive()


def mint(key: rsa.RSAPrivateKey, **overrides: object) -> str:
    claims: dict[str, object] = {
        "iss": ISSUER,
        "aud": RESOURCE,
        "exp": datetime.now(UTC) + timedelta(minutes=5),
        "scp": "status:read",
    }
    claims.update(overrides)
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": KID})


def request(
    server: ResourceServer,
    *,
    method: str = "POST",
    path: str = "/tools/status",
    token: str | None = None,
) -> Response:
    headers = {} if token is None else {"Authorization": f"Bearer {token}"}
    connection = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    try:
        connection.request(method, path, headers=headers)
        response = connection.getresponse()
        return Response(
            response.status, dict(response.getheaders()), json.loads(response.read())
        )
    finally:
        connection.close()


def test_no_token_advertises_metadata(server: ResourceServer) -> None:
    response = request(server)
    assert response.status == 401
    assert (
        response.headers["WWW-Authenticate"]
        == f'Bearer resource_metadata="{RESOURCE}{METADATA}"'
    )


def test_bad_signature(server: ResourceServer, other_key: rsa.RSAPrivateKey) -> None:
    response = request(server, token=mint(other_key))
    assert response.status == 401
    assert 'error="invalid_token"' in response.headers["WWW-Authenticate"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"iss": "https://other.example.com"},
        {"aud": "https://other.example.com"},
        {"aud": f"{RESOURCE}/downstream"},
        {"aud": [RESOURCE, f"{RESOURCE}/downstream"]},
        {"exp": datetime(2000, 1, 1, tzinfo=UTC)},
        {"exp": "9999999999"},
    ],
    ids=[
        "wrong-issuer",
        "wrong-audience",
        "downstream-token",
        "multiple-audiences",
        "expired",
        "non-numeric-expiry",
    ],
)
def test_invalid_claims(
    server: ResourceServer,
    signing_key: rsa.RSAPrivateKey,
    overrides: dict[str, object],
) -> None:
    response = request(server, token=mint(signing_key, **overrides))
    assert response.status == 401
    assert 'error="invalid_token"' in response.headers["WWW-Authenticate"]


def test_missing_scope(server: ResourceServer, signing_key: rsa.RSAPrivateKey) -> None:
    token = mint(signing_key, scope="report:read")
    response = request(server, path="/tools/report", token=token)
    assert response.status == 403
    challenge = response.headers["WWW-Authenticate"]
    assert challenge.startswith("Bearer ")
    assert 'error="insufficient_scope"' in challenge
    assert 'scope="report:read"' in challenge
    assert f'resource_metadata="{RESOURCE}{METADATA}"' in challenge


def test_valid_token(server: ResourceServer, signing_key: rsa.RSAPrivateKey) -> None:
    response = request(server, token=mint(signing_key, scp="other:read status:read"))
    assert response.status == 200
    assert response.body == {"tool": "status"}


def test_scope_claim_without_scp(
    server: ResourceServer, signing_key: rsa.RSAPrivateKey
) -> None:
    token = jwt.encode(
        {
            "iss": ISSUER,
            "aud": [RESOURCE],
            "exp": datetime.now(UTC) + timedelta(minutes=5),
            "scope": "status:read report:read",
        },
        signing_key,
        algorithm="RS256",
        headers={"kid": KID},
    )
    response = request(server, path="/tools/report", token=token)
    assert response.status == 200
    assert response.body == {"tool": "report"}


def test_metadata(server: ResourceServer) -> None:
    response = request(server, method="GET", path=METADATA)
    assert response.status == 200
    assert response.body == {
        "resource": RESOURCE,
        "authorization_servers": [ISSUER],
        "scopes_supported": ["report:read", "status:read"],
        "bearer_methods_supported": ["header"],
    }
