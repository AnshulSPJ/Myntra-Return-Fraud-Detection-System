from fastapi import APIRouter
from backend.database import get_db
from backend.services import order_service

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("/user/{user_id}")
def get_user_orders(user_id: int):
    with get_db() as conn:
        return order_service.get_user_orders(conn, user_id)


@router.get("/{order_id}")
def get_order_detail(order_id: int):
    with get_db() as conn:
        return order_service.get_order_detail(conn, order_id)


@router.get("/{order_id}/items")
def get_order_items(order_id: int):
    with get_db() as conn:
        return order_service.get_order_items(conn, order_id)
