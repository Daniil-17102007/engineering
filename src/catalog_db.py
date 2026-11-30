"""Подключение каталога к базе данных проекта."""

import os
from collections.abc import Iterator
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session


@lru_cache
def get_engine() -> Engine:
    """Создать движок по тому же DATABASE_URL, который использует Alembic."""
    load_dotenv()
    return create_engine(os.environ["DATABASE_URL"])


def get_session() -> Iterator[Session]:
    """Открыть сессию и завершить транзакцию после обработки запроса."""
    with Session(get_engine()) as session, session.begin():
        yield session