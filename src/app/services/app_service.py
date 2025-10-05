from typing import Optional
from typing import List

from pathlib import Path
import asyncio
import os
import sys


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.schemas.user import UserIdentificators, UserAll
from src.app.schemas.app import AppIdentificators, AppAll, AppAllName
from src.app.schemas.app import GetAppsByCategory
from src.app.schemas.app import Category

from src.app.db.database import SessionLocal
from src.app.db.models import AppBase, UserBase
from src.app.db.models import CategoryBase
from sqlalchemy import select
from src.app.schemas.user import UserCreate
import hashlib

from src.app.db.crud import (get_apps_by_category, get_categories, 
                             get_app_by_id, get_app_screenshots_paths, 
                             get_top_apps_category, get_app_icon_path,
                             get_app_by_title, get_category_by_id)
    


class AppService:
    """Сервис, который работает с ORM моделями и преобразует их в Pydantic схемы.

    Предполагается, что Pydantic-модели имеют `orm_mode = True`, поэтому
    FastAPI/Pydantic смогут сериализовать ORM объекты напрямую.
    """

    def get_apk_path(self, app: AppIdentificators) -> Optional[str]:
        """Возвращает путь к apk-файлу (apk_file_url) для приложения с заданным id."""
        app = get_app_by_id(app.id) if app.id != None else get_app_by_title(app.title)
        return get_app_by_id(app.id).apk_file_url

    def get_user_info(self, user: UserIdentificators) -> Optional[UserAll]:
        pass

    def user_create(self, user: UserCreate) -> UserCreate:
        pass

    def get_app_info(self, app: AppIdentificators) -> Optional[AppAll]:
        respapp = get_app_by_id(app.id)
        if respapp == None:
            return None
        
        category = get_category_by_id(respapp.category_id)

        return AppAllName(
            id= respapp.id,
            title = respapp.title,
            category_name=category.ru_name,
            apk_file_url=respapp.apk_file_url,
            icon_url=respapp.icon_url,
            price = respapp.price,
            description=respapp.description,
            size = respapp.size,
            version=respapp.version,
            developer_company_name=respapp.developer_company_name,
            age_rule=respapp.age_rule
        )
    
    def get_apps_by_category(self, category_app_info: GetAppsByCategory) -> Optional[List[AppAll]]:
        return get_apps_by_category(category_app_info.category_id, limit = category_app_info.quantity_apps)

    def get_all_categories(self) -> List[Category]:
        return get_categories()

    def get_app_images_paths(self, app: AppIdentificators) -> List[str]:
        return get_app_screenshots_paths(app.id)
    
    def get_top_apps(self, quantity: int = 10, category: Category | None = None) -> List[AppAllName]:
        return get_top_apps_category(quantity, str(category.id) if category != None else None)

    def get_app_icon_path(self, app: AppIdentificators):
        return get_app_icon_path(app.id)

    def get_app_by_title(self, app: AppBase):    
        respapp = get_app_by_title(app.title)
        if respapp == None:
            return None
        
        category = get_category_by_id(respapp.category_id)

        return AppAllName(
            id= respapp.id,
            title = respapp.title,
            category_name=category.ru_name,
            apk_file_url=respapp.apk_file_url,
            icon_url=respapp.icon_url,
            price = respapp.price,
            description=respapp.description,
            size = respapp.size,
            version=respapp.version,
            developer_company_name=respapp.developer_company_name,
            age_rule=respapp.age_rule
        )
    
    
from src.app.db import test_data as td
from src.app.db.database import SessionLocal, engine
from src.app.db.models import AppBase, UserBase, Base as ORMBase


def setup():
    ORMBase.metadata.create_all(bind=engine)
    info = td.setup_test_data()
    print("[debugger_tests] seeded:", info)


def teardown():
    print("[debugger_tests] tearing down test DB")
    td.teardown_test_data(drop_all=False)



if __name__ == '__main__':
    appserv = AppService()

    teardown()
    try:
        info = setup()
        result = appserv.get_apps_by_category(GetAppsByCategory(category_id=1, quantity_apps=5))

    finally:
        teardown()


