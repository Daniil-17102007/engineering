"""CRUD и выборки каталога в рамках переданной сессии."""

from collections.abc import Sequence
from typing import Generic, TypeVar

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from src.dtos.catalog_requests import DishWrite, RestaurantWrite
from src.models.catalog import Dish, Restaurant
from src.patterns.strategy.filters import DishFilter

Entity = TypeVar("Entity", Restaurant, Dish)
Payload = TypeVar("Payload", RestaurantWrite, DishWrite)


class CatalogRepository(Generic[Entity, Payload]):
    model: type[Entity]

    def __init__(self, session: Session):
        self.session = session

    def create(self, data: Payload) -> Entity:
        row = self.model(**data.model_dump())
        self.session.add(row)
        self.session.flush()
        return row

    def get_by_id(self, entity_id: str) -> Entity | None:
        return self.session.get(self.model, entity_id)

    def list_all(self) -> list[Entity]:
        return list(
            self.session.scalars(
                select(self.model).order_by(self.model.name, self.model.id)
            )
        )

    def update(self, entity_id: str, data: Payload) -> Entity | None:
        row = self.get_by_id(entity_id)
        if row is not None:
            for field, value in data.model_dump().items():
                setattr(row, field, value)
            self.session.flush()
        return row

    def delete(self, entity_id: str) -> bool:
        row = self.get_by_id(entity_id)
        if row is None:
            return False
        self.session.delete(row)
        self.session.flush()
        return True


class RestaurantRepository(CatalogRepository[Restaurant, RestaurantWrite]):
    model = Restaurant

    def search(self, name: str) -> list[Restaurant]:
        query = select(Restaurant).where(
            Restaurant.name.icontains(name, autoescape=True)
        )
        return list(
            self.session.scalars(query.order_by(Restaurant.name, Restaurant.id))
        )


class DishRepository(CatalogRepository[Dish, DishWrite]):
    model = Dish

    def menu(self, restaurant_id: str) -> list[Dish]:
        query = select(Dish).where(Dish.restaurant_id == restaurant_id)
        return list(self.session.scalars(query.order_by(Dish.name, Dish.id)))

    def search(self, term: str | None, filters: Sequence[DishFilter]) -> list[Dish]:
        query = select(Dish).join(Dish.restaurant)
        if term:
            query = query.where(
                or_(
                    Dish.name.icontains(term, autoescape=True),
                    Dish.ingredients.icontains(term, autoescape=True),
                )
            )
        for strategy in filters:
            query = strategy.apply(query)
        return list(self.session.scalars(query.order_by(Dish.name, Dish.id)))
