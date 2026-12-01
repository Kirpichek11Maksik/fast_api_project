from pydantic import BaseModel, ConfigDict, Field, model_validator
from schema.supply_models import DeviceType, Brand


class Capacity_Device(BaseModel):
    human: int | None = Field(None, ge=300, le=3000)
    photo: int | None = Field(None, ge=300, le=3000)
    card: int | None = Field(None, ge=300, le=3000)
    event: int | None = Field(None, ge=150000, le=150000)


class DeviceCreateSchema(BaseModel):
    device_type: DeviceType
    brand: Brand
    location: str
    ip: str
    ser_number: str
    capacity_device: Capacity_Device
    supply_id: int
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_bracket(self):
        if self.device_type == DeviceType.BRACKET:
            if self.brand != Brand.MAXIM:
                raise ValueError("Бренд кронштейнов только Maxim")
            c = self.capacity_device
            if any(v is not None for v in (c.human, c.photo, c.card, c.event)):
                raise ValueError("Кронштейн не хранит людей, оставьте поля пустыми")
        return self

    @model_validator(mode="after")
    def validate_router(self):
        if self.device_type == DeviceType.ROUTER:
            if self.brand != Brand.MIKROTIK:
                raise ValueError("Бренд роутеров только MikroTik")
            c = self.capacity_device
            if any(v is not None for v in (c.human, c.photo, c.card, c.event)):
                raise ValueError("Роутер не хранит людей, оставьте поля пустыми")
        return self


class DeviceSchema(DeviceCreateSchema):
    id: int
    user_id: int | None = None
    model_config = ConfigDict(from_attributes=True, extra="ignore")