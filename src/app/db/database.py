# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Настройки подключения к базе данных
# Читаем из окружения DATABASE_URL, если задано. Тесты устанавливают
# DATABASE_URL в формат sqlite+aiosqlite:///path/to/db. Для синхронного
# SQLAlchemy engine мы конвертируем aiosqlite URL в обычный sqlite URL.
raw_url = os.getenv("DATABASE_URL", "sqlite:///./marketplace.db")
if raw_url.startswith("sqlite+aiosqlite://"):
    # convert sqlite+aiosqlite:///... -> sqlite:///...
    DATABASE_URL = raw_url.replace("sqlite+aiosqlite://", "sqlite://", 1)
else:
    DATABASE_URL = raw_url

# Создаем engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Создаем фабрику сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Функция для получения сессии
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()