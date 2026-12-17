from pydantic import BaseModel, Field


class YandexUserData(BaseModel):
    id: int
    login: str
    default_email: str
    access_token: str

class CodeAuthLogin(BaseModel):
    email: str
    code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class EmailCodeRequest(BaseModel):
    email: str