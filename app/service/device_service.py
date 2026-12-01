from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from excepction import DeviceNotFound
from models import Devices, Supply
from service.cache_service import CacheServiceDevice
from schema.device_models import DeviceSchema


class DeviceService:
    def __init__(self, session: AsyncSession, cach_device: CacheServiceDevice):
        self.session = session
        self.cached_device = cach_device

    async def get_devices(self) -> list[DeviceSchema]:
        cached = await self.cached_device.get_devices()
        if cached is not None:
            return cached
        devices = (await self.session.scalars(select(Devices))).all()
        result = [DeviceSchema.model_validate(d) for d in devices]
        await self.cached_device.set_devices(result)
        return result

    async def get_device(self, ser_num: str) -> Devices | None:
        return await self.session.scalar(
            select(Devices).where(Devices.ser_number == ser_num)
        )

    async def create_device(self, device: Devices) -> Devices:
        supply = await self.session.get(Supply, device.supply_id)
        validate_device = await self.session.scalar(select(Devices).where(Devices.ser_number == device.ser_number))

        if supply is None:
            raise ValueError("Поставка не найдена")
        if (supply.device_type, supply.brand) != (device.device_type, device.brand):
            raise ValueError("Тип или бренд не совпадает с поставкой")
        count = await self.session.scalar(
            select(func.count()).select_from(Devices).where(Devices.supply_id == supply.id)
        )
        if validate_device is not None:
            raise ValueError("Девайс с таким серийником уже существует в базе")

        if count >= supply.quantity:
            raise ValueError("Все устройства этой поставки уже заведены")
        
        self.session.add(device)        
        await self.session.commit()
        await self.cached_device.invalidate()
        return device

    async def location_device_rename(self, ser_number: str, location: str) -> Devices:
        device = await self.session.scalar(
            select(Devices).where(Devices.ser_number == ser_number)
        )
        if device is None:
            raise DeviceNotFound
        device.location = location
        await self.session.commit()
        await self.cached_device.invalidate()
        return device

    async def delete_device(self, ser_num: str) -> bool:
        result = await self.session.execute(
            delete(Devices).where(Devices.ser_number == ser_num)
        )
        await self.session.commit()
        await self.cached_device.invalidate()
        return result.rowcount > 0