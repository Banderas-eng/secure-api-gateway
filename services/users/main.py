from fastapi import FastAPI

app = FastAPI(title="users")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/users/me")
def me():
    return {"user": "anonymous"}