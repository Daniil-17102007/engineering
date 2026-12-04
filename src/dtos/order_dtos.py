"""Схемы запросов и ответов для корзины и заказов (Pydantic DTO)."""

from pydantic import BaseModel, ConfigDict, Field


class CartItemResponse(BaseModel):
    """Элемент корзины пользователя."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="ID позиции в корзине", examples=[1])
    dish_name: str = Field(..., description="Название блюда", examples=["Маргарита"])
    price: float = Field(..., gt=0, description="Цена за единицу товара", examples=[650.0])
    quantity: int = Field(..., gt=0, description="Количество порций", examples=[2])
    total: float = Field(..., ge=0, description="Итоговая стоимость позиции", examples=[1300.0])


class OrderCreateRequest(BaseModel):
    """Запрос на оформление заказа."""

    address_text: str = Field(
        ...,
        min_length=3,
        description="Адрес доставки заказа",
        examples=["г. Волгоград, ул. Ленина, д. 10, кв. 5"],
    )


class OrderSummaryResponse(BaseModel):
    """Краткий ответ при создании заказа."""

    id: int = Field(..., description="ID созданного заказа", examples=[101])


class OrderItemInfo(BaseModel):
    """Позиция внутри оформленного заказа."""

    name: str = Field(..., description="Название блюда", examples=["Маргарита"])
    quantity: int = Field(..., gt=0, description="Количество порций", examples=[2])


class OrderResponse(BaseModel):
    """Информация о заказе пользователя."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="ID заказа", examples=[101])
    status: str = Field(..., description="Текущий статус заказа", examples=["Создан"])
    total_price: float = Field(..., ge=0, description="Итоговая сумма заказа", examples=[1300.0])
    address: str = Field(
        ...,
        description="Адрес доставки",
        examples=["г. Волгоград, ул. Ленина, д. 10, кв. 5"],
    )
    created_at: str = Field(
        ...,
        description="Дата и время создания заказа",
        examples=["04.12.2026 21:30"],
    )
    items: list[OrderItemInfo] = Field(
        default_factory=list,
        description="Список блюд в заказе",
        examples=[[{"name": "Маргарита", "quantity": 2}]],
    )