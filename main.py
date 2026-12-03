from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Food Delivery App API")

class OrderCreateRequest(BaseModel):
    address_id: int

class OrderResponse(BaseModel):
    id: int
    status: str
    total_price: float
    address_id: int

@app.post("/orders/", response_model=OrderResponse)
def create_order(order_data: OrderCreateRequest):
    return OrderResponse(id=1, status="Создан", total_price=1500.0, address_id=order_data.address_id)

@app.get("/")
def read_root():
    return {"message": "Добро пожаловать!"}
