"""Рестораны, блюда и категории каталога."""

from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


def new_id() -> str:
    return str(uuid4())


class Restaurant(Base):
    __tablename__ = "restaurants"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 0 AND 5"),
        CheckConstraint("delivery_minutes >= 0"),
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(200), index=True)
    cuisine: Mapped[str] = mapped_column(String(100))
    rating: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    delivery_minutes: Mapped[int]
    dishes: Mapped[list[Dish]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan"
    )


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    dishes: Mapped[list[Dish]] = relationship(
        back_populates="category", passive_deletes="all"
    )


class Dish(Base):
    __tablename__ = "dishes"
    __table_args__ = (
        CheckConstraint("price >= 0"),
        CheckConstraint("rating BETWEEN 0 AND 5"),
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    restaurant_id: Mapped[str] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE"), index=True
    )
    category_id: Mapped[str] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), index=True
    )
    name: Mapped[str] = mapped_column(String(200), index=True)
    ingredients: Mapped[str]
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    rating: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    restaurant: Mapped[Restaurant] = relationship(back_populates="dishes")
    category: Mapped[Category] = relationship(back_populates="dishes")
    order_items: Mapped[list[OrderItem]] = relationship(back_populates="dish")
    orders: Mapped[list[Order]] = relationship(secondary="order_items", viewonly=True)
