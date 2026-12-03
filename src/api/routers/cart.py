"""Маршруты корзины и оформления заказа."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.routers.auth import CurrentUser
from src.catalog_db import get_session
from src.dtos.cart_requests import CartAddItemRequest, CheckoutRequest
from src.dtos.cart_responses import CartResponse, OrderResponse
from src.mappers.cart_mapper import to_cart_dto
from src.mappers.order_mapper import to_order_dto
from src.patterns.facade.order_facade import OrderCheckoutFacade
from src.repositories.cart_repo import CartRepository

router = APIRouter(prefix="/cart", tags=["Корзина"])
DbSession = Annotated[Session, Depends(get_session)]


@router.get("", response_model=CartResponse)
def get_cart(current_user: CurrentUser, session: DbSession) -> CartResponse:
    cart = CartRepository(session).get_or_create(current_user.id)
    session.commit()
    return to_cart_dto(cart)


@router.post("", response_model=CartResponse)
def add_item(
    payload: CartAddItemRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> CartResponse:
    try:
        cart = CartRepository(session).add_item(
            user_id=current_user.id,
            dish_id=payload.dish_id,
            quantity=payload.quantity,
        )
        session.commit()
        return to_cart_dto(cart)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/checkout", response_model=OrderResponse)
def checkout(
    payload: CheckoutRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> OrderResponse:
    try:
        order = OrderCheckoutFacade(session).place_order(
            user_id=current_user.id,
            address_id=payload.address_id,
            payment_method=payload.payment_method,
        )
        session.commit()
        return to_order_dto(order)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc