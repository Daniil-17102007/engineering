"""Схемы ответа FastAPI."""

from pydantic import ConfigDict

from src.dtos.catalog_requests import DishWrite, RestaurantWrite


class RestaurantResponse(RestaurantWrite):
    model_config = ConfigDict(from_attributes=True)
    id: str


class DishResponse(DishWrite):
    model_config = ConfigDict(from_attributes=True)
    id: str
