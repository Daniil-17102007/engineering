"""Взаимозаменяемые критерии отбора блюд."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from sqlalchemy import Select, func

from src.models.catalog import Dish, Restaurant


class DishFilter(Protocol):
    def apply(self, query: Select[tuple[Dish]]) -> Select[tuple[Dish]]: ...


@dataclass(frozen=True)
class PriceFilter:
    minimum: Decimal | None
    maximum: Decimal | None

    def apply(self, query: Select[tuple[Dish]]) -> Select[tuple[Dish]]:
        if self.minimum is not None:
            query = query.where(Dish.price >= self.minimum)
        if self.maximum is not None:
            query = query.where(Dish.price <= self.maximum)
        return query


@dataclass(frozen=True)
class RatingFilter:
    minimum: Decimal

    def apply(self, query: Select[tuple[Dish]]) -> Select[tuple[Dish]]:
        return query.where(Dish.rating >= self.minimum)


@dataclass(frozen=True)
class CuisineFilter:
    cuisine: str

    def apply(self, query: Select[tuple[Dish]]) -> Select[tuple[Dish]]:
        return query.where(func.lower(Restaurant.cuisine) == func.lower(self.cuisine))


@dataclass(frozen=True)
class DeliveryFilter:
    maximum: int

    def apply(self, query: Select[tuple[Dish]]) -> Select[tuple[Dish]]:
        return query.where(Restaurant.delivery_minutes <= self.maximum)
