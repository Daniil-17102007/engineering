"""Модели заказов, позиций заказа (many-to-many Order <-> Dish) и курьеров."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.catalog import Dish, new_id


class Courier(Base):
    __tablename__ = "couriers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="available")

    orders: Mapped[list[Order]] = relationship(back_populates="courier")


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("total_amount >= 0", name="ck_orders_total_nonneg"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    address_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("addresses.id", ondelete="SET NULL"), nullable=True
    )
    courier_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("couriers.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="created")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))

    user: Mapped[User] = relationship(back_populates="orders")
    courier: Mapped[Courier | None] = relationship(back_populates="orders")
    order_items: Mapped[list[OrderItem]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    dishes: Mapped[list[Dish]] = relationship(secondary="order_items", viewonly=True)


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_order_items_quantity_gt_zero"),
        CheckConstraint("unit_price >= 0", name="ck_order_items_price_nonneg"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    order_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("orders.id", ondelete="CASCADE"), index=True
    )
    dish_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("dishes.id", ondelete="RESTRICT"), index=True
    )
    quantity: Mapped[int] = mapped_column(nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    order: Mapped[Order] = relationship(back_populates="order_items")
    dish: Mapped[Dish] = relationship(back_populates="order_items")