"""FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from shero_backend.config.database import init_db
from shero_backend.services.orders import get_all_orders, get_order


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/orders")
def list_orders() -> list[dict]:
    return get_all_orders()


@app.get("/orders/{order_id}")
def read_order(order_id: str) -> dict:
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
