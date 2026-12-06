from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import jwt
from jwt import PyJWK, PyJWKClient, PyJWKSet
from jwt.exceptions import InvalidTokenError, PyJWTError


class TokenVerifier:
    """Verify RS256 access tokens using keys from a configured JWKS."""

    def __init__(self, *, issuer: str, audience: str, jwks: Path | str) -> None:
        self.issuer = issuer
        self.audience = audience
        self.key_client: PyJWKClient | None = None
        self.local_keys: list[PyJWK] = []
        if isinstance(jwks, Path):
            self.local_keys = PyJWKSet.from_json(jwks.read_text(encoding="utf-8")).keys
        else:
            url = urlsplit(jwks)
            if url.scheme != "https" or not url.hostname:
                raise ValueError("The JWKS URL must use HTTPS")
            self.key_client = PyJWKClient(jwks, timeout=5)

    def _signing_key(self, kid: str) -> PyJWK:
        if self.key_client is not None:
            return self.key_client.get_signing_key(kid)
        for key in self.local_keys:
            if key.key_id == kid and key.public_key_use in (None, "sig"):
                return key
        raise InvalidTokenError("No matching signing key")

    def verify(self, token: str) -> frozenset[str]:
        """Return only the verified token's scopes."""
        try:
            header = jwt.get_unverified_header(token)
            kid = header.get("kid")
            if header.get("alg") != "RS256" or not isinstance(kid, str) or not kid:
                raise InvalidTokenError("Expected RS256 and a signing key ID")
            key = self._signing_key(kid)
            if key.algorithm_name != "RS256":
                raise InvalidTokenError("Expected an RS256 signing key")
            claims = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                issuer=self.issuer,
                audience=self.audience,
                options={"require": ["iss", "aud", "exp"]},
            )
        except (PyJWTError, ValueError, TypeError, OverflowError) as exc:
            raise InvalidTokenError("Invalid access token") from exc

        if claims["aud"] not in (self.audience, [self.audience]):
            raise InvalidTokenError("Expected a single resource audience")
        if type(claims["exp"]) not in (int, float):
            raise InvalidTokenError("Expected a numeric expiry")
        return _granted_scopes(claims)


def _granted_scopes(claims: dict[str, Any]) -> frozenset[str]:
    """Read grants from scp (delegated), then roles (app-only), then scope.

    The first claim present wins. Combining claims could add grants.
    """
    if "scp" in claims:
        return _split_scopes(claims["scp"])
    roles = claims.get("roles")
    if roles is not None:
        if not isinstance(roles, list) or not all(isinstance(r, str) for r in roles):
            raise InvalidTokenError("Expected roles to be a list of strings")
        if any(" " in role for role in roles):
            raise InvalidTokenError("Expected role values without spaces")
        return frozenset(role for role in roles if role)
    return _split_scopes(claims.get("scope", ""))


def _split_scopes(value: object) -> frozenset[str]:
    if not isinstance(value, str):
        raise InvalidTokenError("Expected a space-separated scope string")
    return frozenset(scope for scope in value.split(" ") if scope)
