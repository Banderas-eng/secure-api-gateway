from fastapi import FastAPI

app = FastAPI(title="users")

ORDERS = [
    {"id": 1, "items": "book", "owner": "James"},
    {"id": 2, "items": "pens", "owner": "John"}
]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/orders")
def list_orders():
    return ORDERS

@app.get("/orders/admin")
def admin_stats():
    return {"total_orders": len(ORDERS)}

