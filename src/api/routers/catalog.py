"""Маршруты публичного каталога."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.catalog_db import get_session
from src.dtos.catalog_requests import DishQuery
from src.dtos.catalog_responses import DishResponse, RestaurantResponse
from src.models.catalog import Dish, Restaurant
from src.repositories.catalog_repo import DishRepository, RestaurantRepository
from src.services.catalog_service import CatalogService, RestaurantMissing

router = APIRouter(tags=["Каталог"])


def get_catalog(session: Annotated[Session, Depends(get_session)]) -> CatalogService:
    return CatalogService(RestaurantRepository(session), DishRepository(session))


Service = Annotated[CatalogService, Depends(get_catalog)]


@router.get("/restaurants", response_model=list[RestaurantResponse])
def restaurants(
    service: Service, name: Annotated[str | None, Query(max_length=200)] = None
) -> list[Restaurant]:
    return service.list_restaurants(name)


@router.get("/restaurants/{id}/menu", response_model=list[DishResponse])
def menu(id: str, service: Service) -> list[Dish]:
    try:
        return service.menu(id)
    except RestaurantMissing as error:
        raise HTTPException(404, "Ресторан не найден") from error


@router.get("/dishes/search", response_model=list[DishResponse])
def search_dishes(
    params: Annotated[DishQuery, Query()], service: Service
) -> list[Dish]:
    return service.search(params)
