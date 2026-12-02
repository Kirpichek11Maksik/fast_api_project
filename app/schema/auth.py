from pydantic import BaseModel, Field


class YandexUserData(BaseModel):
    id: int
    login: str
    default_email: str
    access_token: str
