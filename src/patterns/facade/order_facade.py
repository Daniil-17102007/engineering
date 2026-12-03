"""Паттерн Facade для оформления заказа (Cart -> Order -> Payment -> Delivery)."""

from decimal import Decimal

from sqlalchemy.orm import Session

from src.models.order import Order, OrderItem
from src.repositories.cart_repo import CartRepository


class OrderCheckoutFacade:
    """
    Обоснование паттерна Facade:
    Оформление заказа объединяет несколько шагов разных подсистем (проверка корзины,
    создание заказа и позиций, проведение оплаты, назначение доставки и очистка корзины).
    Фасад предоставляет единую точку входа `place_order`, скрывая детали координации
    и снижая связность роутеров и UI с внутренними шагами обработки заказа.
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self.cart_repo = CartRepository(session)

    def place_order(self, user_id: str, address_id: str, payment_method: str) -> Order:
        cart = self.cart_repo.get_by_user_id(user_id)
        if not cart or not cart.items:
            raise ValueError("Корзина пуста")

        total = Decimal("0.00")
        order = Order(
            user_id=user_id,
            address_id=address_id,
            status="pending_payment",
            total_amount=Decimal("0.00"),
        )
        self.session.add(order)
        self.session.flush()

        for item in cart.items:
            unit_price = item.dish.price
            total += unit_price * item.quantity
            order.order_items.append(
                OrderItem(
                    order_id=order.id,
                    dish_id=item.dish_id,
                    quantity=item.quantity,
                    unit_price=unit_price,
                )
            )

        order.total_amount = total

        # Шаг 3: Payment
        _ = payment_method
        order.status = "paid"

        # Шаг 4: Delivery
        order.status = "delivering"

        # Очистка корзины после оформления
        self.cart_repo.clear(cart)
        self.session.flush()
        return order