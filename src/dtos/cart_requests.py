# src/dtos/cart_requests.py
from pydantic import BaseModel, Field


class CartAddItemRequest(BaseModel):
    dish_id: str = Field(min_length=1, max_length=64)
    quantity: int = Field(default=1, gt=0)


class CheckoutRequest(BaseModel):
    address_id: str = Field(min_length=1, max_length=64)
    payment_method: str = Field(default="card", min_length=1, max_length=50)