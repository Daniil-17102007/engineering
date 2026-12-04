"""Модели запросов и ответов каталога для OpenAPI."""

from pydantic import BaseModel, ConfigDict, Field


class RestaurantCreateRequest(BaseModel):
    """Данные для создания и обновления ресторана."""

    name: str = Field(min_length=1, description="Название ресторана", examples=["Волга"])
    cuisine: str = Field(min_length=1, description="Тип кухни", examples=["Русская"])
    rating: float = Field(ge=0, le=5, description="Рейтинг от 0 до 5", examples=[4.5])


class RestaurantResponse(RestaurantCreateRequest):
    """Ресторан в каталоге."""

    model_config = ConfigDict(from_attributes=True)
    id: int = Field(description="Идентификатор ресторана", examples=[17])


class DishCreateRequest(BaseModel):
    """Данные для создания и обновления блюда."""

    restaurant_id: int = Field(gt=0, description="Идентификатор ресторана", examples=[17])
    name: str = Field(min_length=1, description="Название блюда", examples=["Пельмени"])
    price: float = Field(gt=0, description="Цена в рублях", examples=[350.0])
    description: str | None = Field(
        default=None, description="Описание блюда", examples=["С говядиной"]
    )


class DishResponse(DishCreateRequest):
    """Блюдо в меню ресторана."""

    model_config = ConfigDict(from_attributes=True)
    id: int = Field(description="Идентификатор блюда", examples=[12])
