import pytest

def test_register_user_success(client):
    """Успешная регистрация пользователя."""
    response = client.post("/auth/register", data={"username": "testuser", "password": "password123"})
    # Ожидаем редирект (303) или успех (200), так как TestClient может следовать редиректу
    assert response.status_code in [200, 303]

def test_register_user_empty_password(client):
    """Граничное условие: пустой пароль (ошибка валидации)."""
    response = client.post("/auth/register", data={"username": "testuser", "password": ""})
    # FastAPI вернет 422 Unprocessable Entity при пустом поле (т.к. Form(...) required)
    assert response.status_code == 422

def test_register_duplicate_username(client):
    """Ошибка при попытке зарегистрировать существующий логин."""
    client.post("/auth/register", data={"username": "user1", "password": "pass"})
    response = client.post("/auth/register", data={"username": "user1", "password": "pass"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Пользователь уже существует"

def test_login_wrong_password(client):
    """Ошибка при вводе неверного пароля."""
    client.post("/auth/register", data={"username": "user1", "password": "correct"})
    response = client.post("/auth/login", data={"username": "user1", "password": "wrong"})
    assert response.status_code == 400
    assert "Неверный логин или пароль" in response.json()["detail"]

def test_login_success(client):
    """Успешный вход и получение cookie."""
    client.post("/auth/register", data={"username": "user2", "password": "password123"})
    # Отключаем автоматический переход по редиректу, чтобы увидеть ответ 303 и куки
    response = client.post("/auth/login", data={"username": "user2", "password": "password123"}, follow_redirects=False)
    assert response.status_code == 303
    assert "user_id" in response.cookies