from pydantic import BaseModel

class Category(BaseModel):
    id: int
    ru_name: str
    slug: str