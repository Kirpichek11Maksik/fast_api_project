from pydantic import BaseModel


class UserLoginSchema(BaseModel):
    user_id: int
    access_token: str

class LoginRequestSchema(BaseModel):
    identifier: str
    password: str

class UserCreateSchema(BaseModel):
    username: str
    password: str
    email: str

class YandexUserCreateSchema(BaseModel):
    username: str | None = None
    password: str | None = None
    yandex_access_token: str | None = None
    email: str | None = None