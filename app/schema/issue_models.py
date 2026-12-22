from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SupplyIssueCreateSchema(BaseModel):
    quantity: int = Field(gt=0)
    location: str = Field(default="Склад", min_length=1, max_length=255)
    fullname: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)

class DeviceIssueCreateSchema(BaseModel):
    location: str = Field(min_length=1, max_length=255)
    fullname: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)

class DeviceIssueSchema(BaseModel):
    id: int
    device_id: int
    location: str | None
    fullname: str | None = None
    description: str | None = None
    issued_by_user_id: int = Field(validation_alias="issued_by")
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
    issued_by_user_id: int
    issued_by_username: str | None
    issued_at: datetime


class IssueDetailsUpdateSchema(BaseModel):
    location: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
