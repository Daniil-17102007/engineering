# src/dtos/cart_responses.py
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class CartItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    dish_id: str
    dish_name: str
    unit_price: Decimal
    quantity: int
    subtotal: Decimal


class CartResponse(BaseModel):
    id: str
    user_id: str
    items: list[CartItemResponse]
    total_amount: Decimal


class OrderResponse(BaseModel):
    id: str
    user_id: str
    status: str
    total_amount: Decimal
    message: str = "Заказ успешно оформлен"