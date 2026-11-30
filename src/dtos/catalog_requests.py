"""Входные данные каталога."""

from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Name = Annotated[str, Field(min_length=1, max_length=200)]
Label = Annotated[str, Field(min_length=1, max_length=100)]
Identifier = Annotated[str, Field(min_length=1, max_length=64)]
Price = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
Rating = Annotated[Decimal, Field(ge=0, le=5, decimal_places=2)]
Minutes = Annotated[int, Field(ge=0)]


class CatalogInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class RestaurantWrite(CatalogInput):
    name: Name
    cuisine: Label
    rating: Rating
    delivery_minutes: Minutes


class DishWrite(CatalogInput):
    name: Name
    ingredients: str
    restaurant_id: Identifier
    category_id: Identifier
    price: Price
    rating: Rating


class DishQuery(CatalogInput):
    q: Name | None = None
    min_price: Price | None = None
    max_price: Price | None = None
    min_rating: Rating | None = None
    cuisine: Label | None = None
    max_delivery_minutes: Minutes | None = None

    @model_validator(mode="after")
    def validate_prices(self) -> Self:
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("Минимальная цена превышает максимальную")
        return self
