import base64
import pytest
from main import (
    DBCartItem,
    DBDish,
    DBOrder,
    DBOrderItem,
    DBRestaurant,
    DBUser,
    pwd_context,
)
from tests.conftest import TestingSessionLocal


def _admin_headers() -> dict[str, str]:
    token = base64.b64encode(b"admin:12345").decode("ascii")
    return {"Authorization": f"Basic {token}"}


@pytest.fixture
def fake_user(client):
    """Создает пользователя в тестовой БД и возвращает авторизованного клиента и объект юзера."""
    db = TestingSessionLocal()
    try:
        user = DBUser(
            username="order_tester",
            password_hash=pwd_context.hash("secret123"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        user_id = user.id
    finally:
        db.close()

    client.cookies.set("user_id", str(user_id))
    return client, user_id


@pytest.fixture
def fake_order(fake_user):
    """Создает тестовый заказ в БД и возвращает его ID."""
    _, user_id = fake_user
    db = TestingSessionLocal()
    try:
        order = DBOrder(
            user_id=user_id,
            address_text="г. Волгоград, ул. Ленина, д. 1",
            status="Создан",
            total_price=300.0,
            items=[
                DBOrderItem(dish_name="Тестовое блюдо", quantity=2, price=150.0),
            ],
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        order_id = order.id
    finally:
        db.close()

    return order_id


def test_create_order_empty_cart_returns_400(fake_user):
    """Попытка оформить заказ при пустой корзине возвращает 400 с 'Корзина пуста'."""
    authed_client, _ = fake_user

    response = authed_client.post(
        "/orders/",
        json={"address_text": "г. Волгоград, ул. Пушкина, д. 10"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Корзина пуста"


def test_add_to_cart_and_check_total_amount(fake_user):
    """Добавление в корзину и проверка подсчета суммы (2 блюда по 150 = 300)."""
    authed_client, _ = fake_user

    db = TestingSessionLocal()
    try:
        restaurant = DBRestaurant(name="Тестовое кафе", cuisine="Домашняя", rating=4.7)
        db.add(restaurant)
        db.commit()
        db.refresh(restaurant)

        dish = DBDish(
            restaurant_id=restaurant.id,
            name="Тестовый бургер",
            price=150.0,
            description="Описание блюда",
        )
        db.add(dish)
        db.commit()
        db.refresh(dish)
        dish_id = dish.id
    finally:
        db.close()

    add_resp_1 = authed_client.post(f"/cart/add/{dish_id}")
    add_resp_2 = authed_client.post(f"/cart/add/{dish_id}")
    assert add_resp_1.status_code == 200
    assert add_resp_2.status_code == 200

    cart_response = authed_client.get("/cart/")
    assert cart_response.status_code == 200
    cart_data = cart_response.json()
    assert len(cart_data) == 1
    assert cart_data[0]["quantity"] == 2
    assert cart_data[0]["price"] == 150.0
    assert cart_data[0]["total"] == 300.0


def test_admin_update_order_status_to_delivered(fake_user, fake_order):
    """Изменение статуса заказа в админке на 'Доставлен'."""
    authed_client, _ = fake_user

    update_response = authed_client.put(
        f"/admin/orders/{fake_order}/status",
        params={"new_status": "Доставлен"},
        headers=_admin_headers(),
    )
    assert update_response.status_code == 200

    orders_response = authed_client.get("/orders/")
    assert orders_response.status_code == 200
    orders = orders_response.json()
    target_order = next((o for o in orders if o["id"] == fake_order), None)
    assert target_order is not None
    assert target_order["status"] == "Доставлен"