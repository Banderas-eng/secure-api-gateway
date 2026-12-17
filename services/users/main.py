from fastapi import Depends, FastAPI

from security import current_user

app = FastAPI(title="users")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/users/me")
def me(claims: dict = Depends(current_user)):
    return {
        "user": claims.get("preferred_username"),
        "roles": claims.get("realm_access", {}).get("roles", []),
    }