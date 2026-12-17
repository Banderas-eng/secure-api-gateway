import os

import jwt
from fastapi import Depends, Header, HTTPException

ISSUER = os.environ["ISSUER"]
jwks = jwt.PyJWKClient(os.environ["JWKS_URL"])


def current_user(authorization: str = Header(default="")):
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "missing token")
    token = authorization[7:]
    try:
        key = jwks.get_signing_key_from_jwt(token).key
        return jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={"verify_aud": False},
        )
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"invalid token: {e}")


def require_role(role):
    def check(claims: dict = Depends(current_user)):
        roles = claims.get("realm_access", {}).get("roles", [])
        if role not in roles:
            raise HTTPException(403, f"{role} role required")
        return claims

    return check