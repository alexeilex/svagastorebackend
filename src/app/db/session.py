import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# По умолчанию используем sqlite для локальной разработки, можно переопределить через DATABASE_URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/sqlite.db")

engine = create_async_engine(DATABASE_URL, future=True, echo=False)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Простой фабричный метод для получения асинхронной сессии.

    Используйте его через `async with get_session() as session:` или напрямую
    ``async with AsyncSessionLocal() as session:``
    """
    async with AsyncSessionLocal() as session:
        yield session
