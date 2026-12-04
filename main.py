from fastapi import FastAPI, HTTPException, Depends, Request, status, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from datetime import datetime
from passlib.context import CryptContext

# Импорт твоих новых DTO
from src.dtos.auth_dtos import UserRegisterRequest, UserLoginRequest, UserResponse

from src.dtos.catalog_dtos import (
    DishCreateRequest,
    DishResponse,
    RestaurantCreateRequest,
    RestaurantResponse,
)
from src.dtos.order_dtos import (
    CartItemResponse,
    OrderCreateRequest,
    OrderResponse,
    OrderSummaryResponse,
)


# --- 1. База Данных ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./food_delivery.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class DBUser(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    addresses = relationship("DBAddress", back_populates="user")

class DBAddress(Base):
    __tablename__ = "addresses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String)
    full_address = Column(String)
    user = relationship("DBUser", back_populates="addresses")

class DBRestaurant(Base):
    __tablename__ = "restaurants"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    cuisine = Column(String)
    rating = Column(Float)

class DBDish(Base):
    __tablename__ = "dishes"
    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    name = Column(String)
    price = Column(Float)
    description = Column(String)

class DBOrder(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    address_text = Column(String)
    status = Column(String, default="Создан")
    total_price = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    items = relationship("DBOrderItem", back_populates="order")

class DBOrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    dish_name = Column(String)
    quantity = Column(Integer)
    price = Column(Float)
    order = relationship("DBOrder", back_populates="items")

class DBCartItem(Base):
    __tablename__ = "cart_items"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    dish_id = Column(Integer, ForeignKey("dishes.id"))
    quantity = Column(Integer, default=1)

Base.metadata.create_all(bind=engine)


# --- 3. Настройка FastAPI и Теги ---
tags_metadata = [
    {"name": "Авторизация", "description": "Вход и регистрация пользователей"},
    {"name": "Каталог", "description": "Рестораны и блюда"},
    {"name": "Корзина", "description": "Управление корзиной"},
    {"name": "Заказы", "description": "Оформление и история заказов"},
    {"name": "Админ", "description": "Управление ресторанами, блюдами и заказами"},
]

app = FastAPI(
    title="Food Delivery App", 
    version="1.0.0",
    openapi_tags=tags_metadata
)
templates = Jinja2Templates(directory="templates")
security = HTTPBasic()

# Глобальный обработчик ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=400 if isinstance(exc, HTTPException) else 500,
        content={"detail": str(exc) if isinstance(exc, HTTPException) else "Внутренняя ошибка сервера"},
    )

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "admin" or credentials.password != "12345":
        raise HTTPException(status_code=401, detail="Неверный логин или пароль", headers={"WWW-Authenticate": "Basic"})
    return credentials.username

def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id: return None
    return db.query(DBUser).get(int(user_id))

# --- 4. API Каталога ---
CATALOG_NOT_FOUND = {404: {"description": "Ресторан не найден"}}
ADMIN_BAD_DATA = {400: {"description": "Некорректные данные"}}


@app.get(
    "/restaurants/", response_model=list[RestaurantResponse], tags=["Каталог"],
    summary="Список ресторанов", responses=CATALOG_NOT_FOUND,
)
def get_restaurants(db: Session = Depends(get_db)):
    """Получить все рестораны. Пустой каталог возвращается как пустой список."""
    return db.query(DBRestaurant).all()


@app.get(
    "/restaurants/{restaurant_id}/menu", response_model=list[DishResponse], tags=["Каталог"],
    summary="Меню ресторана", responses=CATALOG_NOT_FOUND,
)
def get_menu(restaurant_id: int, db: Session = Depends(get_db)):
    """Получить блюда выбранного ресторана или 404, если ресторан не существует."""
    if db.get(DBRestaurant, restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Ресторан не найден")
    return db.query(DBDish).filter(DBDish.restaurant_id == restaurant_id).all()

# --- 5. API Корзины и Заказов ---
ORDER_CART_RESPONSES = {
    400: {"description": "Корзина пуста"},
    404: {"description": "Не найдено"},
}


@app.post(
    "/cart/add/{dish_id}",
    tags=["Корзина"],
    summary="Добавить блюдо в корзину",
    responses=ORDER_CART_RESPONSES,
)
def add_to_cart(dish_id: int, request: Request, db: Session = Depends(get_db)):
    """Добавляет выбранное блюдо в корзину текущего пользователя."""
    user = get_current_user(request, db)
    if not user:
        raise HTTPException(401, "Войдите в аккаунт")
    item = (
        db.query(DBCartItem)
        .filter(DBCartItem.dish_id == dish_id, DBCartItem.user_id == user.id)
        .first()
    )
    if item:
        item.quantity += 1
    else:
        db.add(DBCartItem(dish_id=dish_id, user_id=user.id, quantity=1))
    db.commit()
    return {"message": "OK"}


@app.get(
    "/cart/",
    response_model=list[CartItemResponse],
    tags=["Корзина"],
    summary="Получить корзину",
    responses=ORDER_CART_RESPONSES,
)
def get_cart(request: Request, db: Session = Depends(get_db)):
    """Возвращает позиции в корзине пользователя и подсчитанную стоимость."""
    user = get_current_user(request, db)
    if not user:
        return []
    items = db.query(DBCartItem).filter(DBCartItem.user_id == user.id).all()
    result = []
    for i in items:
        dish = db.query(DBDish).get(i.dish_id)
        if dish:
            result.append(
                {
                    "id": i.id,
                    "dish_name": dish.name,
                    "price": dish.price,
                    "quantity": i.quantity,
                    "total": dish.price * i.quantity,
                }
            )
    return result


@app.post(
    "/cart/update/{item_id}",
    tags=["Корзина"],
    summary="Изменить количество в корзине",
    responses=ORDER_CART_RESPONSES,
)
def update_cart(item_id: int, quantity: int, request: Request, db: Session = Depends(get_db)):
    """Обновляет количество позиции в корзине либо удаляет её при quantity <= 0."""
    user = get_current_user(request, db)
    if not user:
        raise HTTPException(401)
    item = (
        db.query(DBCartItem)
        .filter(DBCartItem.id == item_id, DBCartItem.user_id == user.id)
        .first()
    )
    if item:
        if quantity <= 0:
            db.delete(item)
        else:
            item.quantity = quantity
        db.commit()
    return {"message": "OK"}


@app.post(
    "/orders/",
    response_model=OrderSummaryResponse,
    tags=["Заказы"],
    summary="Оформить заказ",
    responses=ORDER_CART_RESPONSES,
)
def create_order(order: OrderCreateRequest, request: Request, db: Session = Depends(get_db)):
    """Создает заказ из корзины пользователя и очищает корзину."""
    user = get_current_user(request, db)
    if not user:
        raise HTTPException(401, "Войдите в аккаунт")
    cart_items = db.query(DBCartItem).filter(DBCartItem.user_id == user.id).all()
    if not cart_items:
        raise HTTPException(400, "Корзина пуста")
    total = 0
    order_items = []
    for ci in cart_items:
        dish = db.query(DBDish).get(ci.dish_id)
        total += dish.price * ci.quantity
        order_items.append(
            DBOrderItem(dish_name=dish.name, quantity=ci.quantity, price=dish.price)
        )
    new_order = DBOrder(
        user_id=user.id,
        address_text=order.address_text,
        total_price=total,
        items=order_items,
    )
    db.add(new_order)
    db.query(DBCartItem).filter(DBCartItem.user_id == user.id).delete()
    db.commit()
    db.refresh(new_order)
    return {"id": new_order.id}


@app.get(
    "/orders/",
    response_model=list[OrderResponse],
    tags=["Заказы"],
    summary="История заказов",
    responses=ORDER_CART_RESPONSES,
)
def get_orders(request: Request, db: Session = Depends(get_db)):
    """Возвращает список заказов текущего пользователя."""
    user = get_current_user(request, db)
    if not user:
        return []
    orders = (
        db.query(DBOrder)
        .filter(DBOrder.user_id == user.id)
        .order_by(DBOrder.id.desc())
        .all()
    )
    return [
        {
            "id": o.id,
            "status": o.status,
            "total_price": o.total_price,
            "address": o.address_text,
            "created_at": o.created_at.strftime("%d.%m.%Y %H:%M"),
            "items": [{"name": i.dish_name, "quantity": i.quantity} for i in o.items],
        }
        for o in orders
    ]
# --- 6. Админка ---
@app.post(
    "/admin/restaurants/", response_model=RestaurantResponse, tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Создать ресторан", responses=ADMIN_BAD_DATA,
)
def create_restaurant(data: RestaurantCreateRequest, db: Session = Depends(get_db)):
    """Добавить ресторан и вернуть его данные с присвоенным ID."""
    new_r = DBRestaurant(name=data.name, cuisine=data.cuisine, rating=data.rating)
    db.add(new_r); db.commit(); db.refresh(new_r); return new_r

@app.put(
    "/admin/restaurants/{restaurant_id}", response_model=RestaurantResponse, tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Изменить ресторан", responses={**ADMIN_BAD_DATA, 404: {"description": "Ресторан не найден"}},
)
def update_restaurant(restaurant_id: int, data: RestaurantCreateRequest, db: Session = Depends(get_db)):
    """Обновить название, кухню и рейтинг выбранного ресторана."""
    r = db.query(DBRestaurant).get(restaurant_id)
    if not r: raise HTTPException(404)
    r.name = data.name; r.cuisine = data.cuisine; r.rating = data.rating
    db.commit(); return r

@app.delete(
    "/admin/restaurants/{restaurant_id}", tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Удалить ресторан", responses=ADMIN_BAD_DATA,
)
def delete_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    """Удалить ресторан и его меню."""
    db.query(DBDish).filter(DBDish.restaurant_id == restaurant_id).delete()
    db.query(DBRestaurant).filter(DBRestaurant.id == restaurant_id).delete()
    db.commit(); return {"message": "OK"}

@app.post(
    "/admin/dishes/", response_model=DishResponse, tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Добавить блюдо", responses=ADMIN_BAD_DATA,
)
def create_dish(data: DishCreateRequest, db: Session = Depends(get_db)):
    """Создать блюдо в меню существующего ресторана."""
    if db.get(DBRestaurant, data.restaurant_id) is None:
        raise HTTPException(status_code=400, detail="Указан неизвестный ресторан")
    new_d = DBDish(restaurant_id=data.restaurant_id, name=data.name, price=data.price, description=data.description)
    db.add(new_d); db.commit(); db.refresh(new_d); return new_d

@app.put(
    "/admin/dishes/{dish_id}", response_model=DishResponse, tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Изменить блюдо", responses={**ADMIN_BAD_DATA, 404: {"description": "Блюдо не найдено"}},
)
def update_dish(dish_id: int, data: DishCreateRequest, db: Session = Depends(get_db)):
    """Обновить сведения о блюде и привязку к ресторану."""
    d = db.query(DBDish).get(dish_id)
    if not d: raise HTTPException(404)
    if db.get(DBRestaurant, data.restaurant_id) is None:
        raise HTTPException(status_code=400, detail="Указан неизвестный ресторан")
    d.name = data.name; d.price = data.price; d.description = data.description; d.restaurant_id = data.restaurant_id
    db.commit(); return d

@app.delete(
    "/admin/dishes/{dish_id}", tags=["Админ"], dependencies=[Depends(verify_admin)],
    summary="Удалить блюдо", responses=ADMIN_BAD_DATA,
)
def delete_dish(dish_id: int, db: Session = Depends(get_db)):
    """Удалить блюдо из меню и позиций корзины."""
    db.query(DBCartItem).filter(DBCartItem.dish_id == dish_id).delete()
    db.query(DBDish).filter(DBDish.id == dish_id).delete()
    db.commit(); return {"message": "OK"}

@app.get("/admin/all-data", tags=["Админ"], dependencies=[Depends(verify_admin)])
def get_all_data(db: Session = Depends(get_db)):
    return {"restaurants": db.query(DBRestaurant).all(), "dishes": db.query(DBDish).all()}

@app.put("/admin/orders/{order_id}/status", tags=["Админ"], dependencies=[Depends(verify_admin)])
def update_order_status(order_id: int, new_status: str, db: Session = Depends(get_db)):
    order = db.query(DBOrder).get(order_id)
    if order: order.status = new_status; db.commit()
    return {"message": "OK"}

@app.get("/admin/all-orders", tags=["Админ"], dependencies=[Depends(verify_admin)])
def get_all_orders(db: Session = Depends(get_db)):
    orders = db.query(DBOrder).order_by(DBOrder.id.desc()).all()
    return [{"id": o.id, "status": o.status, "total_price": o.total_price, "address": o.address_text, "created_at": o.created_at.strftime("%d.%m.%Y %H:%M"), "items": [{"name": i.dish_name, "quantity": i.quantity} for i in o.items]} for o in orders]

# --- 7. Авторизация ---
@app.post("/auth/register", tags=["Авторизация"], summary="Регистрация пользователя", responses={400: {"description": "Пользователь уже существует"}})
def register(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    """Создает нового пользователя. Если логин занят — возвращает ошибку 400."""
    if db.query(DBUser).filter(DBUser.username == username).first(): 
        raise HTTPException(400, "Пользователь уже существует")
    user = DBUser(username=username, password_hash=pwd_context.hash(password))
    db.add(user); db.commit(); db.refresh(user)
    return RedirectResponse(url="/login-page", status_code=303)

@app.post("/auth/login", tags=["Авторизация"], summary="Вход в систему", responses={400: {"description": "Неверный логин или пароль"}})
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    """Проверяет логин и пароль, выдает cookie для сессии."""
    user = db.query(DBUser).filter(DBUser.username == username).first()
    if not user or not pwd_context.verify(password, user.password_hash): 
        raise HTTPException(400, "Неверный логин или пароль")
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="user_id", value=str(user.id), httponly=True)
    return response

@app.get("/auth/logout", tags=["Авторизация"])
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_id")
    return response

@app.post("/profile/add-address", tags=["Авторизация"])
def add_address(title: str = Form(...), full_address: str = Form(...), request: Request = None, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user: raise HTTPException(401)
    db.add(DBAddress(user_id=user.id, title=title, full_address=full_address))
    db.commit()
    return RedirectResponse(url="/profile", status_code=303)

# --- 8. UI ---
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request=request, name="index.html", context={"user": get_current_user(request, db)})

@app.get("/menu/{restaurant_id}", response_class=HTMLResponse)
def menu_page(request: Request, restaurant_id: int, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request=request, name="menu.html", context={"user": get_current_user(request, db), "restaurant_id": restaurant_id})

@app.get("/cart-page", response_class=HTMLResponse)
def cart_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login-page")
    addresses = db.query(DBAddress).filter(DBAddress.user_id == user.id).all()
    return templates.TemplateResponse(request=request, name="cart.html", context={"user": user, "addresses": addresses})

@app.get("/orders-page", response_class=HTMLResponse)
def orders_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login-page")
    return templates.TemplateResponse(request=request, name="orders.html", context={"user": user})

@app.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login-page")
    addresses = db.query(DBAddress).filter(DBAddress.user_id == user.id).all()
    return templates.TemplateResponse(request=request, name="profile.html", context={"user": user, "addresses": addresses})

@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, credentials: HTTPBasicCredentials = Depends(security)):
    verify_admin(credentials)
    return templates.TemplateResponse(request=request, name="admin.html")

@app.get("/admin-orders-page", response_class=HTMLResponse)
def admin_orders_page(request: Request, credentials: HTTPBasicCredentials = Depends(security)):
    verify_admin(credentials)
    return templates.TemplateResponse(request=request, name="admin_orders.html")

# --- 9. Данные ---
@app.on_event("startup")
def seed_data():
    db = SessionLocal()
    if db.query(DBRestaurant).count() == 0:
        r1 = DBRestaurant(name="Pizza Napoli", cuisine="Итальянская", rating=4.8)
        r2 = DBRestaurant(name="Sushi Time", cuisine="Японская", rating=4.5)
        db.add_all([r1, r2]); db.commit(); db.refresh(r1); db.refresh(r2)
        db.add_all([DBDish(restaurant_id=r1.id, name="Маргарита", price=650.0, description="Томаты, моцарелла"), DBDish(restaurant_id=r2.id, name="Филадельфия", price=890.0, description="Лосось, сыр")])
        db.commit()
    db.close()