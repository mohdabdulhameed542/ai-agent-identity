"""Create a throwaway key, write its public JWKS, and print a test access token.

The private key exists only in this process and is never written to disk.
Run it before serve.py so the server reads the matching JWKS file.
"""

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

KID = "sample-key"


def main() -> None:
    parser = argparse.ArgumentParser(description="Print a test token for serve.py.")
    parser.add_argument("--issuer", required=True, help="Issuer claim to set.")
    parser.add_argument("--jwks-file", type=Path, required=True, help="Output path.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--scp", default="status:read report:read")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
    jwk.update({"kid": KID, "alg": "RS256", "use": "sig"})
    args.jwks_file.write_text(json.dumps({"keys": [jwk]}), encoding="utf-8")

    claims = {
        "iss": args.issuer,
        "aud": f"http://127.0.0.1:{args.port}",
        "exp": datetime.now(UTC) + timedelta(minutes=10),
        "scp": args.scp,
    }
    print(jwt.encode(claims, key, algorithm="RS256", headers={"kid": KID}))


if __name__ == "__main__":
    main()
