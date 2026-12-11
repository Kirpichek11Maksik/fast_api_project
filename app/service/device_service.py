from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from excepction import DeviceNotFound
from models import DeviceIssue, Devices, Supply, SupplyIssue, UserProfile
from service.cache_service import CacheServiceDevice
from schema.device_models import DeviceSchema
from schema.supply_models import DeviceType


class DeviceService:
    def __init__(self, session: AsyncSession, cach_device: CacheServiceDevice):
        self.session = session
        self.cached_device = cach_device

    async def get_devices(self) -> list[DeviceSchema]:
        cached = await self.cached_device.get_devices()
        if cached is not None:
            return cached
        rows = (
            await self.session.execute(
                select(Devices, DeviceIssue, UserProfile.username)
                .outerjoin(DeviceIssue, DeviceIssue.device_id == Devices.id)
                .outerjoin(UserProfile, UserProfile.id == DeviceIssue.issued_by)
            )
        ).all()
        result = [
            self._device_with_issue_info(device, issue, username)
            for device, issue, username in rows
        ]
        await self.cached_device.set_devices(result)
        return result

    @staticmethod
    def _device_with_issue_info(
        device: Devices,
        issue: DeviceIssue | None,
        username: str | None,
    ) -> DeviceSchema:
        return DeviceSchema.model_validate(device).model_copy(
            update={
                "issue_location": issue.location if issue else None,
                "issue_fullname": issue.fullname if issue else None,
                "issue_description": issue.description if issue else None,
                "issued_at": issue.issued_at if issue else None,
                "issued_by_id": issue.issued_by if issue else None,
                "issued_by_username": username,
            }
        )

    async def get_bracket_stock(self) -> dict[str, int | str]:
        received_result = await self.session.execute(
            select(func.coalesce(func.sum(Supply.quantity), 0)).where(
                Supply.device_type == DeviceType.BRACKET.value
            )
        )
        total_received = received_result.scalar_one()

        issued_result = await self.session.execute(
            select(func.coalesce(func.sum(SupplyIssue.quantity), 0))
            .select_from(SupplyIssue)
            .join(Supply, SupplyIssue.supply_id == Supply.id)
            .where(Supply.device_type == DeviceType.BRACKET.value)
        )
        total_issued = issued_result.scalar_one()

        return {
            "device_type": DeviceType.BRACKET.value,
            "total_received": total_received,
            "total_issued": total_issued,
            "available": total_received - total_issued,
        }

    async def get_device(self, model: str) -> DeviceSchema | None:
        row = (
            await self.session.execute(
                select(Devices, DeviceIssue, UserProfile.username)
                .outerjoin(DeviceIssue, DeviceIssue.device_id == Devices.id)
                .outerjoin(UserProfile, UserProfile.id == DeviceIssue.issued_by)
                .where(Devices.model == model)
            )
        ).one_or_none()
        if row is None:
            return None
        device, issue, username = row
        return self._device_with_issue_info(device, issue, username)

    async def create_device(self, device: Devices) -> Devices:
        supply = await self.session.get(Supply, device.supply_id)
        validate_device = await self.session.scalar(select(Devices).where(Devices.model == device.model))
        device.ip = str(device.ip)
        existing_ip = await self.session.scalar(select(Devices).where(Devices.ip == device.ip))
        if supply is None:
            raise ValueError("Поставка не найдена")
        if (supply.device_type, supply.brand) != (device.device_type, device.brand):
            raise ValueError("Тип или бренд не совпадает с поставкой")
        count = await self.session.scalar(
            select(func.count()).select_from(Devices).where(Devices.supply_id == supply.id)
        )
        if validate_device is not None:
            raise ValueError("Девайс с таким моделью уже существует в базе")
        if existing_ip is not None:
            raise ValueError("Девайс с таким ip уже зарегестрирован")
        if count >= supply.quantity:
            raise ValueError("Все устройства этой поставки уже заведены" \
            "")
        
        self.session.add(device)        
        await self.session.commit()
        await self.cached_device.invalidate()
        return device

    async def delete_device(self, model: str) -> bool:
        device = await self.session.scalar(
            select(Devices).where(Devices.model == model)
        )
        if device is None:
            return False
        issue_id = await self.session.scalar(
            select(DeviceIssue.id).where(DeviceIssue.device_id == device.id)
        )
        if issue_id is not None:
            raise ValueError("Нельзя удалить устройство после выдачи")
        result = await self.session.execute(
            delete(Devices).where(Devices.id == device.id)
        )
        await self.session.commit()
        await self.cached_device.invalidate()
        return result.rowcount > 0