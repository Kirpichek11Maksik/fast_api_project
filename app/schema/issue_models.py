from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SupplyIssueCreateSchema(BaseModel):
    quantity: int = Field(gt=0)
    location: str = Field(default="Склад", min_length=1, max_length=255)

class DeviceIssueCreateSchema(BaseModel):
    location: str = Field(min_length=1, max_length=255)

    @field_validator("location")
    @classmethod
    def strip_location(cls, value: str) -> str:
        location = value.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        return location


class DeviceIssueSchema(BaseModel):
    id: int
    device_id: int
    location: str | None
    issued_by: int
    issued_at: datetime

    model_config = ConfigDict(from_attributes=True)
    