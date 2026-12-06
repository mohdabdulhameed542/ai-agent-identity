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


def claims_for(**overrides: object) -> dict[str, object]:
    claims: dict[str, object] = {
        "iss": ISSUER,
        "aud": RESOURCE,
        "exp": datetime.now(UTC) + timedelta(minutes=5),
        "scp": "status:read",
    }
    claims.update(overrides)
    return claims


def encode(
    key: rsa.RSAPrivateKey, claims: dict[str, object], kid: str | None = KID
) -> str:
    headers = {} if kid is None else {"kid": kid}
    return jwt.encode(claims, key, algorithm="RS256", headers=headers)


def mint(key: rsa.RSAPrivateKey, **overrides: object) -> str:
    return encode(key, claims_for(**overrides))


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
        {"iss": f"{ISSUER}/"},
        {"aud": "https://other.example.com"},
        {"aud": f"{RESOURCE}/downstream"},
        {"aud": [RESOURCE, f"{RESOURCE}/downstream"]},
        {"exp": datetime(2000, 1, 1, tzinfo=UTC)},
        {"exp": "9999999999"},
    ],
    ids=[
        "wrong-issuer",
        "issuer-trailing-slash",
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


def without_scp(**overrides: object) -> dict[str, object]:
    claims = claims_for(**overrides)
    del claims["scp"]
    return claims


@pytest.mark.parametrize(
    ("kid", "drop"),
    [
        ("unknown-key", ()),
        (None, ()),
        (KID, ("exp",)),
        (KID, ("iss",)),
        (KID, ("aud",)),
    ],
    ids=["unknown-kid", "missing-kid", "missing-exp", "missing-iss", "missing-aud"],
)
def test_missing_or_unknown_token_parts(
    server: ResourceServer,
    signing_key: rsa.RSAPrivateKey,
    kid: str | None,
    drop: tuple[str, ...],
) -> None:
    claims = claims_for()
    for name in drop:
        del claims[name]
    response = request(server, token=encode(signing_key, claims, kid))
    assert response.status == 401
    assert 'error="invalid_token"' in response.headers["WWW-Authenticate"]


def test_audience_trailing_slash(
    server: ResourceServer, signing_key: rsa.RSAPrivateKey
) -> None:
    assert request(server, token=mint(signing_key, aud=f"{RESOURCE}/")).status == 401
    assert request(server, token=mint(signing_key)).status == 200


def test_app_only_roles(server: ResourceServer, signing_key: rsa.RSAPrivateKey) -> None:
    token = encode(signing_key, without_scp(roles=["status:read"]))
    assert request(server, token=token).status == 200
    other = request(server, path="/tools/report", token=token)
    assert other.status == 403


def test_scp_takes_precedence_over_roles(
    server: ResourceServer, signing_key: rsa.RSAPrivateKey
) -> None:
    token = mint(signing_key, scp="status:read", roles=["report:read"])
    assert request(server, path="/tools/report", token=token).status == 403


def test_roles_entry_with_space(
    server: ResourceServer, signing_key: rsa.RSAPrivateKey
) -> None:
    token = encode(signing_key, without_scp(roles=["status:read report:read"]))
    assert request(server, token=token).status == 401


def test_malformed_roles(
    server: ResourceServer, signing_key: rsa.RSAPrivateKey
) -> None:
    token = encode(signing_key, without_scp(roles="status:read"))
    assert request(server, token=token).status == 401


def test_missing_scope(server: ResourceServer, signing_key: rsa.RSAPrivateKey) -> None:
    token = mint(signing_key, scp="status:read")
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
