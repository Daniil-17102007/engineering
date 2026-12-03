"""Репозиторий корзины."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.cart import Cart, CartItem


class CartRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_user_id(self, user_id: str) -> Cart | None:
        stmt = select(Cart).where(Cart.user_id == user_id)
        return self.session.scalar(stmt)

    def get_or_create(self, user_id: str) -> Cart:
        cart = self.get_by_user_id(user_id)
        if cart is None:
            cart = Cart(user_id=user_id)
            self.session.add(cart)
            self.session.flush()
        return cart

    def add_item(self, user_id: str, dish_id: str, quantity: int) -> Cart:
        if quantity <= 0:
            raise ValueError("Количество должно быть больше 0")
        cart = self.get_or_create(user_id)
        existing = next((i for i in cart.items if i.dish_id == dish_id), None)
        if existing:
            existing.quantity += quantity
        else:
            cart.items.append(CartItem(dish_id=dish_id, quantity=quantity))
        self.session.flush()
        return cart

    def clear(self, cart: Cart) -> None:
        cart.items.clear()
        self.session.flush()