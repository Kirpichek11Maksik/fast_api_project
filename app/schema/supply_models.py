from datetime import date  
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, model_validator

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
    quantity: int = Field(ge=1)
    device_type: DeviceType
    brand: Brand
    unit_price: Decimal = Field(ge=1)
    supplier: str
    data_supply: date
    status_payment: str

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
    quantity: int = Field(ge=1)
    device_type: DeviceType
    brand: Brand
    unit_price: Decimal = Field(ge=1)
    supplier: str
    data_supply: date

    @model_validator(mode="after")
    def validate_type_brand(self):
        check_type_brand(self.device_type, self.brand)
        return self
