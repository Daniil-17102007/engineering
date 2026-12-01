# src/dtos/user_responses.py
from pydantic import BaseModel, ConfigDict, EmailStr


class AddressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    city: str
    street: str
    building: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    is_active: bool
    addresses: list[AddressResponse] = []


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse