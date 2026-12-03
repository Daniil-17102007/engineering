# src/mappers/user_mapper.py
from src.dtos.user_responses import AddressResponse, UserResponse
from src.models.user import Address, User


def to_address_dto(address: Address) -> AddressResponse:
    return AddressResponse.model_validate(address)


def to_user_dto(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        addresses=[to_address_dto(a) for a in user.addresses],
    )