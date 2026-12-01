"""Главная точка входа в приложение FastAPI."""

from fastapi import FastAPI
from src.api.order_router import router as order_router
from src.api.routers.catalog import router as catalog_router
from src.api.routers.auth import router as auth_router
from src.api.routers.cart import router as cart_router
from src.api.routers.profile import router as profile_router

app = FastAPI(
    title="Food Delivery App API",
    description="API для онлайн-заказа еды",
    version="1.0.0"
)

# Подключаем роутеры (сначала создаем app, потом подключаем)
app.include_router(order_router)
app.include_router(catalog_router)
app.include_router(auth_router)
app.include_router(cart_router)
app.include_router(profile_router)

@app.get("/", tags=["Корень"])
def read_root():
    """Проверка, что сервер работает."""
    return {"message": "Добро пожаловать в Food Delivery App API!"}
