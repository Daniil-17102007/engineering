"""Перенос старых объектов без зависимости от расположения их классов."""

from decimal import Decimal
from typing import Protocol

from pydantic import TypeAdapter

from src.dtos.catalog_requests import DishWrite, Identifier, RestaurantWrite
from src.models.catalog import Dish, Restaurant


class LegacyRestaurant(Protocol):
    id: str
    name: str


class LegacyDish(Protocol):
    id: str
    name: str
    price: float | int | Decimal


def map_restaurant(
    old: LegacyRestaurant, *, cuisine: str, rating: Decimal, delivery_minutes: int
) -> Restaurant:
    data = RestaurantWrite(
        name=old.name, cuisine=cuisine, rating=rating, delivery_minutes=delivery_minutes
    )
    return Restaurant(
        id=TypeAdapter(Identifier).validate_python(old.id), **data.model_dump()
    )


def map_dish(
    old: LegacyDish,
    *,
    restaurant_id: str,
    category_id: str,
    ingredients: str,
    rating: Decimal,
) -> Dish:
    data = DishWrite(
        name=old.name,
        price=Decimal(str(old.price)),
        restaurant_id=restaurant_id,
        category_id=category_id,
        ingredients=ingredients,
        rating=rating,
    )
    return Dish(id=TypeAdapter(Identifier).validate_python(old.id), **data.model_dump())
