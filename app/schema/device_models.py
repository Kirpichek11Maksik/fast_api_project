from ipaddress import IPv4Address

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy.orm import mapped_column
from schema.supply_models import DeviceType, Brand


class Capacity_Device(BaseModel):
    human: int | None = Field(None, ge=300, le=3000)
    photo: int | None = Field(None, ge=300, le=3000)
    card: int | None = Field(None, ge=300, le=3000)
    event: int | None = Field(None, ge=150000, le=150000)


class DeviceCreateSchema(BaseModel):
    device_type: DeviceType
    brand: Brand
    location: str = Field(min_length=1, max_length=255)
    ip: IPv4Address
    model: str
    capacity_device: Capacity_Device
    supply_id: int
    model_config = ConfigDict(extra="forbid")


class DeviceSchema(DeviceCreateSchema):
    id: int
    user_id: int | None = None
    ip: str
    model_config = ConfigDict(from_attributes=True, extra="ignore")