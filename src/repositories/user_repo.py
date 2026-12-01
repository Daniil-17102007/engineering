"""Репозитории пользователей и адресов."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import Address, User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: str) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.session.scalar(stmt)

    def create(self, email: str, password_hash: str, full_name: str) -> User:
        user = User(email=email, password_hash=password_hash, full_name=full_name)
        self.session.add(user)
        self.session.flush()
        return user

    def update_name(self, user: User, full_name: str) -> User:
        user.full_name = full_name
        self.session.flush()
        return user


class AddressRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_by_user(self, user_id: str) -> list[Address]:
        stmt = select(Address).where(Address.user_id == user_id)
        return list(self.session.scalars(stmt).all())

    def add(self, user_id: str, city: str, street: str, building: str) -> Address:
        address = Address(user_id=user_id, city=city, street=street, building=building)
        self.session.add(address)
        self.session.flush()
        return address