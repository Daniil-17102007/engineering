# src/mappers/cart_mapper.py
from decimal import Decimal

from src.dtos.cart_responses import CartItemResponse, CartResponse
from src.models.cart import Cart


def to_cart_dto(cart: Cart) -> CartResponse:
    items: list[CartItemResponse] = []
    total = Decimal("0.00")
    for item in cart.items:
        price = item.dish.price if item.dish else Decimal("0.00")
        name = item.dish.name if item.dish else ""
        subtotal = price * item.quantity
        total += subtotal
        items.append(
            CartItemResponse(
                id=item.id,
                dish_id=item.dish_id,
                dish_name=name,
                unit_price=price,
                quantity=item.quantity,
                subtotal=subtotal,
            )
        )
    return CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        items=items,
        total_amount=total,
    )