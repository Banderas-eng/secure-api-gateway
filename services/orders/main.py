from fastapi import Depends, FastAPI

from security import current_user, require_role

app = FastAPI(title="orders")

ORDERS = [
    {"id": 1, "items": "book", "owner": "James"},
    {"id": 2, "items": "pens", "owner": "John"},
]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/orders")
def list_orders(claims: dict = Depends(current_user)):
    return ORDERS


@app.get("/orders/admin")
def admin_stats(claims: dict = Depends(require_role("admin"))):
    return {"total_orders": len(ORDERS)}