from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy import String, Integer, DateTime, Text, Float, ForeignKey, Boolean, Numeric
from sqlalchemy import func
from sqlalchemy.orm import relationship

from datetime import datetime
from typing import Optional
# Note: engine is created in src.app.db.database if needed by scripts.
try:
    # prefer explicit package import when available
    from src.app.db import database as _database
    engine = getattr(_database, "engine", None)
except Exception:
    engine = None

class Base(DeclarativeBase):
    pass

class UserBase(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30))
    role: Mapped[str] = mapped_column(String(20), default="user")  # user, developer, admin
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class CategoryBase(Base):
    __tablename__ = "category"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ru_name: Mapped[str] = mapped_column(String(30), unique=True)
    slug: Mapped[str] = mapped_column(String(30), unique=True)  # для URL

class AppBase(Base):
    __tablename__ = "app"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    developer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))  # внешний ключ
    developer_company_name: Mapped[str] = mapped_column(String(100))
    title: Mapped[str] = mapped_column(String(100))  # увеличил длину для названий
    description: Mapped[str] = mapped_column(Text)  # TEXT для длинных описаний
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"))  # внешний ключ
    icon_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    price: Mapped[float] = mapped_column(Numeric(10, 2), default=0.00)  # для точных денежных расчетов
    version: Mapped[str] = mapped_column(String(20), default="1.0.0")
#    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft, under_review, published, rejected
    apk_file_url: Mapped[str] = mapped_column(String(500))
    size: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # размер в МБ
    download_count: Mapped[int] = mapped_column(Integer, default=0)
    age_rule: Mapped[int] = mapped_column(Integer, default=0)
#    average_rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(), 
        onupdate=func.now()
    )




class PurchaseBase(Base):
    __tablename__ = "purchase"    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    app_id: Mapped[int] = mapped_column(ForeignKey("app.id"))
    purchased_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
#  price_at_purchase: Mapped[float] = mapped_column(Numeric(10, 2))  # цена на момент покупки
 #   transaction_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # ID платежа





'''
class ReviewBase(Base):
    __tablename__ = "review"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    app_id: Mapped[int] = mapped_column(ForeignKey("app.id"))
    rating: Mapped[int] = mapped_column(Integer)  # 1-5 звезд
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(), 
        onupdate=func.now()
    )
'''
print("SVAGA")
