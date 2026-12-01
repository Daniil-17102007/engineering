"""Маршруты профиля пользователя."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.routers.auth import CurrentUser
from src.catalog_db import get_session
from src.dtos.user_requests import ProfileUpdateRequest
from src.dtos.user_responses import UserResponse
from src.mappers.user_mapper import to_user_dto
from src.repositories.user_repo import AddressRepository, UserRepository

router = APIRouter(prefix="/profile", tags=["Профиль"])
DbSession = Annotated[Session, Depends(get_session)]


@router.get("", response_model=UserResponse)
def get_profile(current_user: CurrentUser) -> UserResponse:
    return to_user_dto(current_user)


@router.put("", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> UserResponse:
    user_repo = UserRepository(session)
    if payload.full_name is not None:
        user_repo.update_name(current_user, payload.full_name)
    if payload.city and payload.street and payload.building:
        AddressRepository(session).add(
            user_id=current_user.id,
            city=payload.city,
            street=payload.street,
            building=payload.building,
        )
    session.commit()
    session.refresh(current_user)
    return to_user_dto(current_user)