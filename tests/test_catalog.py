"""Тесты публичного каталога и проверки рейтинга в админке."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Query, Session

from main import DBRestaurant


@pytest.mark.parametrize("empty", [True, False], ids=["empty", "one-restaurant"])
def test_list_restaurants(client: TestClient, empty: bool) -> None:
    """Каталог возвращает список, в том числе при отсутствии ресторанов."""
    restaurant = {"id": 17, "name": "Волга", "cuisine": "Русская", "rating": 4.5}
    rows = [] if empty else [DBRestaurant(**restaurant)]
    with patch.object(Query, "all", autospec=True, return_value=rows) as read:
        response = client.get("/restaurants/")

    read.assert_called_once()
    assert response.status_code == 200
    assert response.json() == ([] if empty else [restaurant])


def test_missing_restaurant_menu(client: TestClient) -> None:
    """Неизвестный ресторан даёт пустое меню или ошибку 404."""
    with (
        patch.object(Session, "get", autospec=True, return_value=None),
        patch.object(Query, "all", autospec=True, return_value=[]),
    ):
        response = client.get("/restaurants/9999/menu")

    assert response.status_code in (200, 404)
    if response.status_code == 200:
        assert response.json() == []
    else:
        assert response.json()["detail"]


def test_negative_restaurant_rating(client: TestClient) -> None:
    """Админка отклоняет отрицательный рейтинг до записи в базу."""
    with patch.object(Session, "add", autospec=True) as add, patch.object(
        Session, "refresh", autospec=True
    ):
        response = client.post(
            "/admin/restaurants/",
            auth=("admin", "12345"),
            json={"name": "Волга", "cuisine": "Русская", "rating": -0.1},
        )

    assert response.status_code in (400, 422)
    add.assert_not_called()
