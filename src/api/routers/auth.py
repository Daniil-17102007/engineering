"""Маршруты регистрации и входа."""

import base64
import hashlib
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from src.catalog_db import get_session
from src.dtos.user_requests import LoginRequest, RegisterRequest
from src.dtos.user_responses import AuthTokenResponse, UserResponse
from src.mappers.user_mapper import to_user_dto
from src.models.user import User
from src.repositories.user_repo import UserRepository

router = APIRouter(prefix="/auth", tags=["Авторизация"])
DbSession = Annotated[Session, Depends(get_session)]


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _make_token(user_id: str) -> str:
    raw = f"user:{user_id}".encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("utf-8")


def get_current_user(
    session: DbSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        decoded = base64.urlsafe_b64decode(token.encode("utf-8")).decode("utf-8")
        _, user_id = decoded.split(":", 1)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Некорректный токен") from exc

    user = UserRepository(session).get_by_id(user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, session: DbSession) -> UserResponse:
    repo = UserRepository(session)
    if repo.get_by_email(payload.email):
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")
    user = repo.create(
        email=payload.email,
        password_hash=_hash_password(payload.password),
        full_name=payload.full_name,
    )
    session.commit()
    session.refresh(user)
    return to_user_dto(user)


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: LoginRequest, session: DbSession) -> AuthTokenResponse:
    repo = UserRepository(session)
    user = repo.get_by_email(payload.email)
    if not user or user.password_hash != _hash_password(payload.password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return AuthTokenResponse(
        access_token=_make_token(user.id),
        user=to_user_dto(user),
    )