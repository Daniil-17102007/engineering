# src/mappers/order_mapper.py
from src.dtos.cart_responses import OrderResponse
from src.models.order import Order


def to_order_dto(order: Order, message: str = "Заказ успешно оформлен") -> OrderResponse:
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=order.total_amount,
        message=message,
    )