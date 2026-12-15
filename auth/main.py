
import os

import jwt
from fastapi import FastAPI, Request, Response

ISSUER = os.environ["ISSUER"]
JWKS_URL = os.environ["JWKS_URL"]
jwks = jwt.PyJWKClient(JWKS_URL)

app = FastAPI(title="auth")

ADMIN_PREFIX = "/orders/admin"


@app.api_route("/verify", methods=["GET", "POST", "PUT", "DELETE"])
def verify(request: Request):
    # 1. Is there a token at all?
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("bearer "):
        return Response("missing token", status_code=401)
    token = header[7:]

    # 2. Is it genuine, unexpired and from our Keycloak?
    try:
        key = jwks.get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False},
        )
    except jwt.PyJWTError as e:
        return Response(f"invalid token: {e}", status_code=401)

    # 3. Does the user have the right role for this path?
    roles = claims.get("realm_access", {}).get("roles", [])
    path = request.headers.get("x-forwarded-uri", "")
    if path.startswith(ADMIN_PREFIX) and "admin" not in roles:
        return Response("admin role required", status_code=403)

    return Response(
        "ok",
        headers={
            "X-User": claims.get("preferred_username", ""),
            "X-Roles": ",".join(roles),
        },
    )