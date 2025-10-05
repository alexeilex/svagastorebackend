from pydantic import BaseModel


class UserBase(BaseModel):
    id: int
    
    model_config = {"from_attributes": True}

class UserIdentificators(UserBase):
    email: str

class UserLogin(UserIdentificators):
    password: str


class UserCreate(UserIdentificators):
    name: str
    password: str

class UserData(UserBase):
    avatar_path: str = ""

class UserAll(BaseModel):
    id: int
    email: str
    name: str
    password: str
    avatar_path: str = ""

    model_config = {"from_attributes": True}
