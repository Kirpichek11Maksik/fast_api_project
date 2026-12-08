from datetime import date  
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, field_validator, model_validator

class DeviceType(str, Enum):
    TERMINAL = "terminal"
    ROUTER = "router"
    BRACKET = "bracket"


class Brand(str, Enum):
    HIKVISION = "Hikvision"
    MIKROTIK = "MikroTik"
    RUIJIE = "Ruijie"
    DAHUA = "Dahua"
    MAXIM = "Maxim"


class Supply(BaseModel):
    id: int
    quantity: int
    device_type: DeviceType
    brand: Brand
    unit_price: Decimal
    supplier: str
    data_supply: date

    class Config:
        from_attributes = True

ALLOWED_BRANDS = {
    DeviceType.TERMINAL: {Brand.DAHUA, Brand.HIKVISION},
    DeviceType.ROUTER: {Brand.MIKROTIK, Brand.RUIJIE},
    DeviceType.BRACKET: {Brand.MAXIM},
}
def check_type_brand(device_type, brand):
    if brand not in ALLOWED_BRANDS[device_type]:
        raise ValueError(f"Бренд {brand.value} не подходит для {device_type.value}")


class CreateSupplySchema(BaseModel):
    quantity: int
    device_type: DeviceType
    brand: Brand
    unit_price: Decimal
    supplier: str
    data_supply: date

    @model_validator(mode="after")
    def validate_type_brand(self):
        check_type_brand(self.device_type, self.brand)
        return self


class SupplyIssueCreateSchema(BaseModel):
    quantity: int = Field(gt=0)
    location: str = Field(min_length=1, max_length=255)

    @field_validator("location")
    @classmethod
    def strip_location(cls, value: str) -> str:
        location = value.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        return location
