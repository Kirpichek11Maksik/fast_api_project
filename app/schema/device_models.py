from datetime import datetime
from ipaddress import IPv4Address

from pydantic import BaseModel, ConfigDict, Field, model_validator
from schema.supply_models import DeviceType, Brand


class Capacity_Device(BaseModel):
    human: int | None = Field(None, ge=300, le=3000)
    photo: int | None = Field(None, ge=300, le=3000)
    card: int | None = Field(None, ge=300, le=3000)
    event: int | None = Field(None, ge=150000, le=150000)


class DeviceBaseSchema(BaseModel):
    device_type: DeviceType
    brand: Brand
    ip: IPv4Address | None
    model: str
    capacity_device: Capacity_Device | None
    supply_id: int
    model_config = ConfigDict(extra="forbid")


class DeviceCreateSchema(DeviceBaseSchema):
    capacity_device: Capacity_Device | None = None

    @model_validator(mode="after")
    def validate_capacity_for_device_type(self):
        if self.device_type == DeviceType.BRACKET:
            raise ValueError("Кронштейны учитываются по количеству, их нельзя создавать как устройства")
        if self.device_type == DeviceType.ROUTER and self.capacity_device is not None:
            raise ValueError("Для роутера нельзя указывать capacity_device")
        if self.device_type != DeviceType.ROUTER and self.capacity_device is None:
            raise ValueError("Для этого типа устройства необходимо указать capacity_device")
        return self


class DeviceUpdateSchema(BaseModel):
    model: str | None = Field(default=None, min_length=1)
    ip: IPv4Address | None = None
    capacity_device: Capacity_Device | None = None
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_model(self):
        if self.model is not None:
            self.model = self.model.strip()
            if not self.model:
                raise ValueError("Модель не может быть пустой")
        if not self.model_fields_set:
            raise ValueError("Укажите хотя бы одно поле для изменения")
        return self


class DeviceSchema(DeviceBaseSchema):
    id: int
    user_id: int | None = None
    ip: str | None
    status: str
    issue_location: str | None = None
    issue_fullname: str | None = None
    issue_description: str | None = None
    issued_at: datetime | None = None
    issued_by_user_id: int | None = None
    issued_by_username: str | None = None
    model_config = ConfigDict(from_attributes=True, extra="ignore")