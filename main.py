from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# --- 1. Настройка Базы Данных (SQLite) ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./food_delivery.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- 2. Модели Базы Данных (Таблицы) ---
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
    address_id = Column(Integer)
    status = Column(String, default="Создан")
    total_price = Column(Float)

# Создаем таблицы (вместо Alembic, чтобы быстро запустить)
Base.metadata.create_all(bind=engine)

# --- 3. Pydantic Схемы (DTO) ---
class RestaurantResponse(BaseModel):
    id: int
    name: str
    cuisine: str
    rating: float
    class Config: from_attributes = True

class DishResponse(BaseModel):
    id: int
    restaurant_id: int
    name: str
    price: float
    description: str | None = None
    class Config: from_attributes = True

class OrderCreateRequest(BaseModel):
    address_id: int

class OrderResponse(BaseModel):
    id: int
    status: str
    total_price: float
    address_id: int
    class Config: from_attributes = True

# --- 4. Настройка FastAPI ---
app = FastAPI(title="Food Delivery App API", version="1.0.0")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 5. API Эндпоинты ---

@app.get("/restaurants/", response_model=list[RestaurantResponse], tags=["Каталог"])
def get_restaurants(db: Session = Depends(get_db)):
    return db.query(DBRestaurant).all()

@app.get("/restaurants/{restaurant_id}/menu", response_model=list[DishResponse], tags=["Каталог"])
def get_menu(restaurant_id: int, db: Session = Depends(get_db)):
    return db.query(DBDish).filter(DBDish.restaurant_id == restaurant_id).all()

@app.post("/orders/", response_model=OrderResponse, tags=["Заказы"])
def create_order(order: OrderCreateRequest, db: Session = Depends(get_db)):
    new_order = DBOrder(address_id=order.address_id, total_price=1500.0)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return new_order

@app.get("/", tags=["Корень"])
def read_root():
    return {"message": "Работает!"}

# --- 6. Заполнение базы тестовыми данными при первом запуске ---
@app.on_event("startup")
def seed_data():
    db = SessionLocal()
    if db.query(DBRestaurant).count() == 0:
        r1 = DBRestaurant(name="Pizza Napoli", cuisine="Итальянская", rating=4.8)
        r2 = DBRestaurant(name="Sushi Time", cuisine="Японская", rating=4.5)
        db.add_all([r1, r2])
        db.commit()
        db.refresh(r1)
        db.refresh(r2)
        
        d1 = DBDish(restaurant_id=r1.id, name="Маргарита", price=650.0, description="Томаты, моцарелла")
        d2 = DBDish(restaurant_id=r2.id, name="Филадельфия", price=890.0, description="Лосось, сыр")
        db.add_all([d1, d2])
        db.commit()
    db.close()