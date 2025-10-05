# crud.py

from pathlib import Path
import asyncio
import os
import sys


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete, and_, or_
from typing import List, Optional, Type, TypeVar, Dict, Any
from src.app.db.database import SessionLocal
from src.app.db.models import Base, UserBase, AppBase, CategoryBase, PurchaseBase #, ReviewBase
from datetime import datetime
import logging

from sqlalchemy import select, func
from typing import List
from src.app.db.models import AppBase, CategoryBase, PurchaseBase


# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

T = TypeVar('T', bound=Base)

class CRUDManager:
    def __init__(self):
        self.session_factory = SessionLocal

    def get_session(self) -> Session:
        return self.session_factory()

db_manager = CRUDManager()

# =============================================================================
# УНИВЕРСАЛЬНЫЕ CRUD ОПЕРАЦИИ
# =============================================================================

def create_object(obj: T, session: Session) -> T:
    """Создание любого объекта"""
    try:
        session.add(obj)
        session.commit()
        session.refresh(obj)
        logger.info(f"Создан объект {type(obj).__name__} с ID: {getattr(obj, 'id', 'N/A')}")
        return obj
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка при создании объекта {type(obj).__name__}: {e}")
        raise e

def get_object_by_id(model: Type[T], obj_id: int, session: Session) -> Optional[T]:
    """Получение объекта по ID"""
    try:
        obj = session.get(model, obj_id)
        if obj:
            logger.info(f"Найден {model.__name__} с ID: {obj_id}")
        return obj
    except Exception as e:
        logger.error(f"Ошибка при поиске {model.__name__} с ID {obj_id}: {e}")
        return None

def get_all_objects(model: Type[T], session: Session, skip: int = 0, limit: int = 100) -> List[T]:
    """Получение всех объектов с пагинацией"""
    try:
        stmt = select(model).offset(skip).limit(limit)
        result = session.execute(stmt)
        objects = result.scalars().all()
        logger.info(f"Найдено {len(objects)} объектов {model.__name__}")
        return objects
    except Exception as e:
        logger.error(f"Ошибка при получении объектов {model.__name__}: {e}")
        return []

def update_object(model: Type[T], obj_id: int, update_data: Dict[str, Any], session: Session) -> Optional[T]:
    """Обновление объекта"""
    try:
        obj = session.get(model, obj_id)
        if obj:
            for key, value in update_data.items():
                if hasattr(obj, key):
                    setattr(obj, key, value)
            session.commit()
            session.refresh(obj)
            logger.info(f"Обновлен {model.__name__} с ID: {obj_id}")
        return obj
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка при обновлении {model.__name__} с ID {obj_id}: {e}")
        return None

def delete_object(model: Type[T], obj_id: int, session: Session) -> bool:
    """Удаление объекта"""
    try:
        obj = session.get(model, obj_id)
        if obj:
            session.delete(obj)
            session.commit()
            logger.info(f"Удален {model.__name__} с ID: {obj_id}")
            return True
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка при удалении {model.__name__} с ID {obj_id}: {e}")
        return False

# =============================================================================
# ФУНКЦИИ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ (UserBase)
# =============================================================================

def create_user(name: str, email: str, password_hash: str, 
                role: str = "user", avatar_url: Optional[str] = None) -> Optional[UserBase]:
    """Создание нового пользователя"""
    with db_manager.get_session() as session:
        try:
            user = UserBase(
                name=name,
                email=email,
                password_hash=password_hash,
                role=role,
                avatar_url=avatar_url
            )
            return create_object(user, session)
        except Exception as e:
            logger.error(f"Ошибка при создании пользователя: {e}")
            return None

def get_user_by_id(user_id: int) -> Optional[UserBase]:
    """Получение пользователя по ID"""
    with db_manager.get_session() as session:
        return get_object_by_id(UserBase, user_id, session)

def get_user_by_email(email: str) -> Optional[UserBase]:
    """Получение пользователя по email"""
    with db_manager.get_session() as session:
        try:
            stmt = select(UserBase).where(UserBase.email == email)
            result = session.execute(stmt)
            user = result.scalar_one_or_none()
            if user:
                logger.info(f"Найден пользователь по email: {email}")
            return user
        except Exception as e:
            logger.error(f"Ошибка при поиске пользователя по email {email}: {e}")
            return None

def get_users(skip: int = 0, limit: int = 100) -> List[UserBase]:
    """Получение всех пользователей"""
    with db_manager.get_session() as session:
        return get_all_objects(UserBase, session, skip, limit)

def get_users_by_role(role: str, skip: int = 0, limit: int = 100) -> List[UserBase]:
    """Получение пользователей по роли"""
    with db_manager.get_session() as session:
        try:
            stmt = select(UserBase).where(UserBase.role == role).offset(skip).limit(limit)
            result = session.execute(stmt)
            users = result.scalars().all()
            logger.info(f"Найдено {len(users)} пользователей с ролью: {role}")
            return users
        except Exception as e:
            logger.error(f"Ошибка при поиске пользователей по роли {role}: {e}")
            return []

def update_user(user_id: int, **kwargs) -> Optional[UserBase]:
    """Обновление данных пользователя"""
    with db_manager.get_session() as session:
        return update_object(UserBase, user_id, kwargs, session)

def delete_user(user_id: int) -> bool:
    """Удаление пользователя"""
    with db_manager.get_session() as session:
        return delete_object(UserBase, user_id, session)

# =============================================================================
# ФУНКЦИИ ДЛЯ КАТЕГОРИЙ (CategoryBase)
# =============================================================================

def create_category(ru_name: str, slug: str) -> Optional[CategoryBase]:
    """Создание новой категории"""
    with db_manager.get_session() as session:
        try:
            category = CategoryBase(ru_name=ru_name, slug=slug)
            return create_object(category, session)
        except Exception as e:
            logger.error(f"Ошибка при создании категории: {e}")
            return None

def get_category_by_id(category_id: int) -> Optional[CategoryBase]:
    """Получение категории по ID"""
    with db_manager.get_session() as session:
        return get_object_by_id(CategoryBase, category_id, session)

def get_category_by_slug(slug: str) -> Optional[CategoryBase]:
    """Получение категории по slug"""
    with db_manager.get_session() as session:
        try:
            stmt = select(CategoryBase).where(CategoryBase.slug == slug)
            result = session.execute(stmt)
            category = result.scalar_one_or_none()
            if category:
                logger.info(f"Найдена категория по slug: {slug}")
            return category
        except Exception as e:
            logger.error(f"Ошибка при поиске категории по slug {slug}: {e}")
            return None

def get_category_by_ru_name(ru_name: str) -> Optional[CategoryBase]:
    """Получение категории по slug"""
    with db_manager.get_session() as session:
        try:
            stmt = select(CategoryBase).where(CategoryBase.ru_name == ru_name)
            result = session.execute(stmt)
            category = result.scalar_one_or_none()
            if category:
                logger.info(f"Найдена категория по ru_name: {ru_name}")
            return category
        except Exception as e:
            logger.error(f"Ошибка при поиске категории по ru_name {ru_name}: {e}")
            return None
        
def get_categories(skip: int = 0, limit: int = 100) -> List[CategoryBase]:
    """Получение всех категорий"""
    with db_manager.get_session() as session:
        return get_all_objects(CategoryBase, session, skip, limit)

def update_category(category_id: int, **kwargs) -> Optional[CategoryBase]:
    """Обновление категории"""
    with db_manager.get_session() as session:
        return update_object(CategoryBase, category_id, kwargs, session)

def delete_category(category_id: int) -> bool:
    """Удаление категории"""
    with db_manager.get_session() as session:
        return delete_object(CategoryBase, category_id, session)

# =============================================================================
# ФУНКЦИИ ДЛЯ ПРИЛОЖЕНИЙ (AppBase)
# =============================================================================

def create_app(developer_id: int, title: str, description: str, category_id: int,
               price: float = 0.0, version: str = "1.0.0",
               apk_file_url: str = "", size: Optional[float] = None,
               icon_url: Optional[str] = None) -> Optional[AppBase]:
    """Создание нового приложения"""
    with db_manager.get_session() as session:
        try:
            app = AppBase(
                developer_id=developer_id,
                title=title,
                description=description,
                category_id=category_id,
                price=price,
                version=version,
                apk_file_url=apk_file_url,
                size=size,
                icon_url=icon_url
            )
            return create_object(app, session)
        except Exception as e:
            logger.error(f"Ошибка при создании приложения: {e}")
            return None

def get_app_by_id(app_id: int) -> Optional[AppBase]:
    """Получение приложения по ID"""
    with db_manager.get_session() as session:
        return get_object_by_id(AppBase, app_id, session)

def get_apps_by_developer(developer_id: int, skip: int = 0, limit: int = 100) -> List[AppBase]:
    """Получение приложений разработчика"""
    with db_manager.get_session() as session:
        try:
            stmt = select(AppBase).where(AppBase.developer_id == developer_id).offset(skip).limit(limit)
            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Найдено {len(apps)} приложений разработчика {developer_id}")
            return apps
        except Exception as e:
            logger.error(f"Ошибка при поиске приложений разработчика {developer_id}: {e}")
            return []

def get_apps_by_category(category_id: int, skip: int = 0, limit: int = 100) -> List[AppBase]:
    """Получение приложений по категории"""
    with db_manager.get_session() as session:
        try:
            stmt = select(AppBase).where(AppBase.category_id == category_id).offset(skip).limit(limit)
            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Найдено {len(apps)} приложений в категории {category_id}")
            return apps
        except Exception as e:
            logger.error(f"Ошибка при поиске приложений в категории {category_id}: {e}")
            return []

def get_published_apps(skip: int = 0, limit: int = 100) -> List[AppBase]:
    """Получение опубликованных приложений"""
    with db_manager.get_session() as session:
        try:
            stmt = select(AppBase).offset(skip).limit(limit)
            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Найдено {len(apps)} опубликованных приложений")
            return apps
        except Exception as e:
            logger.error(f"Ошибка при поиске опубликованных приложений: {e}")
            return []

def get_app_by_title(title: str) -> Optional[AppBase]:
    """Получение приложения по точному названию (title)"""
    with db_manager.get_session() as session:
        try:
            stmt = select(AppBase).where(AppBase.title == title)
            result = session.execute(stmt)
            app = result.scalar_one_or_none()
            if app:
                logger.info(f"Найдено приложение по названию: {title}")
            return app
        except Exception as e:
            logger.error(f"Ошибка при поиске приложения по названию '{title}': {e}")
            return None
        

def search_apps(query: str, skip: int = 0, limit: int = 100) -> List[AppBase]:
    """Поиск приложений по названию и описанию"""
    with db_manager.get_session() as session:
        try:
            search_term = f"%{query}%"
            stmt = select(AppBase).where(
                and_(
                    or_(
                        AppBase.title.ilike(search_term),
                        AppBase.description.ilike(search_term)
                    )
                )
            ).offset(skip).limit(limit)
            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Найдено {len(apps)} приложений по запросу: {query}")
            return apps
        except Exception as e:
            logger.error(f"Ошибка при поиске приложений по запросу {query}: {e}")
            return []

def increment_download_count(app_id: int) -> Optional[AppBase]:
    """Увеличение счетчика загрузок"""
    with db_manager.get_session() as session:
        try:
            app = session.get(AppBase, app_id)
            if app:
                app.download_count += 1
                session.commit()
                session.refresh(app)
                logger.info(f"Увеличен счетчик загрузок приложения {app_id}")
            return app
        except Exception as e:
            session.rollback()
            logger.error(f"Ошибка при увеличении счетчика загрузок приложения {app_id}: {e}")
            return None
        
        
def delete_app(app_id: int) -> bool:
    """Удаление приложения"""
    with db_manager.get_session() as session:
        return delete_object(AppBase, app_id, session)


# =============================================================================
# ФУНКЦИИ ДЛЯ ПОКУПОК (PurchaseBase)
# =============================================================================

def create_purchase(user_id: int, app_id: int, price_at_purchase: float,
                   transaction_id: Optional[str] = None) -> Optional[PurchaseBase]:
    """Создание записи о покупке"""
    with db_manager.get_session() as session:
        try:
            purchase = PurchaseBase(
                user_id=user_id,
                app_id=app_id,
                price_at_purchase=price_at_purchase,
                transaction_id=transaction_id
            )
            return create_object(purchase, session)
        except Exception as e:
            logger.error(f"Ошибка при создании покупки: {e}")
            return None

def get_purchase_by_id(purchase_id: int) -> Optional[PurchaseBase]:
    """Получение покупки по ID"""
    with db_manager.get_session() as session:
        return get_object_by_id(PurchaseBase, purchase_id, session)

def get_user_purchases(user_id: int, skip: int = 0, limit: int = 100) -> List[PurchaseBase]:
    """Получение покупок пользователя"""
    with db_manager.get_session() as session:
        try:
            stmt = select(PurchaseBase).where(PurchaseBase.user_id == user_id).offset(skip).limit(limit)
            result = session.execute(stmt)
            purchases = result.scalars().all()
            logger.info(f"Найдено {len(purchases)} покупок пользователя {user_id}")
            return purchases
        except Exception as e:
            logger.error(f"Ошибка при поиске покупок пользователя {user_id}: {e}")
            return []

def get_app_purchases(app_id: int, skip: int = 0, limit: int = 100) -> List[PurchaseBase]:
    """Получение покупок приложения"""
    with db_manager.get_session() as session:
        try:
            stmt = select(PurchaseBase).where(PurchaseBase.app_id == app_id).offset(skip).limit(limit)
            result = session.execute(stmt)
            purchases = result.scalars().all()
            logger.info(f"Найдено {len(purchases)} покупок приложения {app_id}")
            return purchases
        except Exception as e:
            logger.error(f"Ошибка при поиске покупок приложения {app_id}: {e}")
            return []

def has_user_purchased_app(user_id: int, app_id: int) -> bool:
    """Проверка, купил ли пользователь приложение"""
    with db_manager.get_session() as session:
        try:
            stmt = select(PurchaseBase).where(
                PurchaseBase.user_id == user_id,
                PurchaseBase.app_id == app_id
            )
            result = session.execute(stmt)
            purchase = result.scalar_one_or_none()
            return purchase is not None
        except Exception as e:
            logger.error(f"Ошибка при проверке покупки пользователя {user_id} приложения {app_id}: {e}")
            return False

def get_purchase_stats(user_id: int) -> Dict[str, Any]:
    """Получение статистики покупок пользователя"""
    with db_manager.get_session() as session:
        try:
            # Общее количество покупок
            total_stmt = select(PurchaseBase).where(PurchaseBase.user_id == user_id)
            total_result = session.execute(total_stmt)
            total_purchases = len(total_result.scalars().all())
            
            # Общая сумма покупок
            total_spent_stmt = select(PurchaseBase.price_at_purchase).where(PurchaseBase.user_id == user_id)
            total_spent_result = session.execute(total_spent_stmt)
            total_spent = sum(total_spent_result.scalars().all())
            
            stats = {
                "total_purchases": total_purchases,
                "total_spent": float(total_spent),
                "average_purchase_price": float(total_spent / total_purchases) if total_purchases > 0 else 0
            }
            
            logger.info(f"Статистика покупок пользователя {user_id}: {stats}")
            return stats
        except Exception as e:
            logger.error(f"Ошибка при получении статистики покупок пользователя {user_id}: {e}")
            return {"total_purchases": 0, "total_spent": 0, "average_purchase_price": 0}

def delete_purchase(purchase_id: int) -> bool:
    """Удаление покупки"""
    with db_manager.get_session() as session:
        return delete_object(PurchaseBase, purchase_id, session)

# =============================================================================
# СЛУЖЕБНЫЕ ФУНКЦИИ
# =============================================================================

def get_database_stats() -> Dict[str, Any]:
    """Получение общей статистики базы данных"""
    with db_manager.get_session() as session:
        try:
            stats = {
                "total_users": session.query(UserBase).count(),
                "total_apps": session.query(AppBase).count(),
                "total_categories": session.query(CategoryBase).count(),
                "total_purchases": session.query(PurchaseBase).count(),
                "published_apps": session.query(AppBase).count(),
            }
            logger.info("Получена статистика базы данных")
            return stats
        except Exception as e:
            logger.error(f"Ошибка при получении статистики базы данных: {e}")
            return {}


# =============================================================================
# СКРИНШОТЫ
# =============================================================================

import os

def extract_name(path):
    filename = os.path.basename(path)          # zombie_apocalypse_icon.png
    name_without_ext = os.path.splitext(filename)[0]  # zombie_apocalypse_icon
    if name_without_ext.endswith('_icon'):
        return name_without_ext[:-5]           # удаляем последние 5 символов ('_icon')
    return name_without_ext

def get_app_screenshots_paths(app_id: int) -> List[str]:
    """Получение всех скриншотов приложения"""
    app = get_app_by_id(app_id)
    if not app:
        return []

    # Путь до папки data/apps/icons относительно корня репозитория
    repo_root = Path(__file__).resolve().parents[3]
    icons_dir = repo_root / "data" / "apps" / "images"

    if not icons_dir.exists() or not icons_dir.is_dir():
        logger.warning(f"Icons directory not found: {icons_dir}")
        return []

    # Собираем файлы, начинающиеся с названия приложения или с названия с пробелами заменёнными на _
    title = extract_name(app.icon_url).strip().lower()
    alt_title = title.replace(" ", "_")

    allowed_exts = {".jpg", ".jpeg", ".png", ".webp"}
    screenshots: List[str] = []

    for p in sorted(icons_dir.iterdir()):
        if not p.is_file():
            continue
        name = p.name
        if name.lower().endswith(tuple(allowed_exts)):
            if title and (name.startswith(title) or name.startswith(alt_title)):
                screenshots.append(p)
    return screenshots

def get_app_icon_path(app_id: int) -> str:
    """Получение всех скриншотов приложения"""
    app = get_app_by_id(app_id)
    if not app:
        return []

    # Путь до папки data/apps/icons относительно корня репозитория
    repo_root = Path(__file__).resolve().parents[3]
    icons_dir = repo_root / "data" / "apps" / "icons"

    if not icons_dir.exists() or not icons_dir.is_dir():
        logger.warning(f"Icons directory not found: {icons_dir}")
        return []

    # Собираем файлы, начинающиеся с названия приложения или с названия с пробелами заменёнными на _
    title = (app.title or "").strip().lower()
    alt_title = title.replace(" ", "_")

    allowed_exts = {".jpg", ".jpeg", ".png", ".webp"}
    screenshots: List[str] = []

    for p in sorted(icons_dir.iterdir()):
        if not p.is_file():
            continue
        name = p.name
        if name.lower().endswith(tuple(allowed_exts)):
            if title and (name.startswith(title) or name.startswith(alt_title)):
                return p
    return None

def get_top_apps(quantity: int = 10) -> List[AppBase]:
    """Получение топ-N приложений по количеству загрузок"""
    with db_manager.get_session() as session:
        try:
            stmt = (
                select(AppBase)
                .order_by(AppBase.download_count.desc())
                .limit(quantity)
            )
            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Получено топ-{len(apps)} приложений по загрузкам")
            return apps
        except Exception as e:
            logger.error(f"Ошибка при получении топ-{quantity} приложений: {e}")
            return []


def get_top_apps_category(quantity: int = 10, category: str | None = None) -> List[AppBase]:
    """
    Получение топ-N приложений по количеству загрузок.
    Если указана категория (slug или id), вернуть топ только в ней.
    """
    with db_manager.get_session() as session:
        try:
            # Базовый запрос
            stmt = select(AppBase)

            # Фильтрация по категории, если указана
            if category is not None:
                # Попробуем определить, это id или slug
                if category.isdigit():
                    stmt = stmt.where(AppBase.category_id == int(category))
                else:
                    # Найдём категорию по slug
                    cat_stmt = select(CategoryBase).where(CategoryBase.slug == category)
                    category_obj = session.execute(cat_stmt).scalar_one_or_none()
                    if not category_obj:
                        logger.warning(f"Категория '{category}' не найдена")
                        return []
                    stmt = stmt.where(AppBase.category_id == category_obj.id)

            # Сортировка по популярности (download_count)
            stmt = stmt.order_by(AppBase.download_count.desc()).limit(quantity)

            result = session.execute(stmt)
            apps = result.scalars().all()
            logger.info(f"Получено топ-{len(apps)} приложений (категория={category or 'все'})")
            return apps

        except Exception as e:
            logger.error(f"Ошибка при получении топ-{quantity} приложений (категория={category}): {e}")
            return []
