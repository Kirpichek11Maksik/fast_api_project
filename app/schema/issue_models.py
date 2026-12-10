from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SupplyIssueCreateSchema(BaseModel):
    quantity: int = Field(gt=0)
    location: str = Field(default="Склад", min_length=1, max_length=255)
    fullname: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("location", "fullname")
    @classmethod
    def strip_issue_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Заполните место и получателя выдачи")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

class DeviceIssueCreateSchema(BaseModel):
    location: str = Field(min_length=1, max_length=255)
    fullname: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("location", "fullname")
    @classmethod
    def strip_issue_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Заполните место и получателя выдачи")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class DeviceIssueSchema(BaseModel):
    id: int
    device_id: int
    location: str | None
    fullname: str | None = None
    description: str | None = None
    issued_by: int
    issued_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IssuedBracketSchema(BaseModel):
    id: int
    supply_id: int
    brand: str
    supplier: str
    quantity: int
    location: str | None
    fullname: str | None = None
    description: str | None = None
    issued_by_id: int
    issued_by_username: str | None
    issued_at: datetime


class IssueDetailsUpdateSchema(BaseModel):
    location: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("location", "description")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class IssueLocationHistorySchema(BaseModel):
    id: int
    location: str
    changed_by_id: int | None
    changed_by_username: str | None
    changed_at: datetime
    