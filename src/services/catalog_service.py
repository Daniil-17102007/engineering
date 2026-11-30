"""Прикладные операции каталога."""

from src.dtos.catalog_requests import DishQuery
from src.models.catalog import Dish, Restaurant
from src.patterns.strategy.filters import (
    CuisineFilter,
    DeliveryFilter,
    DishFilter,
    PriceFilter,
    RatingFilter,
)
from src.repositories.catalog_repo import DishRepository, RestaurantRepository


class RestaurantMissing(LookupError):
    """Запрошенного ресторана нет в каталоге."""


class CatalogService:
    def __init__(self, restaurants: RestaurantRepository, dishes: DishRepository):
        self.restaurants = restaurants
        self.dishes = dishes

    def list_restaurants(self, name: str | None) -> list[Restaurant]:
        if name:
            return self.restaurants.search(name)
        return self.restaurants.list_all()

    def menu(self, restaurant_id: str) -> list[Dish]:
        if self.restaurants.get_by_id(restaurant_id) is None:
            raise RestaurantMissing(restaurant_id)
        return self.dishes.menu(restaurant_id)

    def search(self, params: DishQuery) -> list[Dish]:
        filters: list[DishFilter] = []
        if params.min_price is not None or params.max_price is not None:
            filters.append(PriceFilter(params.min_price, params.max_price))
        if params.min_rating is not None:
            filters.append(RatingFilter(params.min_rating))
        if params.cuisine is not None:
            filters.append(CuisineFilter(params.cuisine))
        if params.max_delivery_minutes is not None:
            filters.append(DeliveryFilter(params.max_delivery_minutes))
        return self.dishes.search(params.q, filters)
