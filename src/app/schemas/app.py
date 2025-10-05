from pydantic import BaseModel
from src.app.schemas.category import Category

class AppBase(BaseModel):
    title: str | None = None
    model_config = {"from_attributes": True}

class AppIdentificators(AppBase):
    id: int | None = None

class AppBaseInfo(AppBase):
    description: str
    size: float
    version: str
    developer_company_name: str
    age_rule: int

class AppCategory(AppBase):
    category_id: int

class AppCategoryName(AppBase):
    category_name: str

class AppPay(AppBase):
    price: float

class AppData(AppBase):
    apk_file_url: str
    icon_url: str



class AppAll(AppIdentificators, AppBaseInfo, AppPay, AppData, AppCategory):
    pass

class AppAllName(AppIdentificators, AppBaseInfo, AppPay, AppData, AppCategoryName):
    pass

class GetAppsByCategory(BaseModel):
    category_id: int
    quantity_apps: int
