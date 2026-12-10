from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models import DeviceIssue, Devices, Supply, SupplyIssue
from schema.supply_models import DeviceType
from excepction import DeviceNotFound, SupplyNotFound
from service.cache_service import CacheServiceDevice


class IssueService:
    def __init__(self, session: AsyncSession, device_cache: CacheServiceDevice):
        self.session = session
        self.device_cache = device_cache

    async def issue_supply(
        self,
        supply_id: int,
        quantity: int,
        user_id: int,
        location: str,
        
    ) -> dict:
        if quantity <= 0:
            raise ValueError("Количество выдаваемых кронштейнов должно быть больше нуля")
        location = location.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        if len(location) > 255:
            raise ValueError("Длина локации не должна превышать 255 символов")

        supply = await self.session.scalar(
            select(Supply).where(Supply.id == supply_id).with_for_update()
        )
        if supply is None:
            raise SupplyNotFound
        if supply.device_type != DeviceType.BRACKET.value:
            raise ValueError("Журнал выдачи доступен только для кронштейнов")

        issued_before = await self._get_issued_quantity(supply_id)
        stock_remaining = supply.quantity - issued_before
        if quantity > stock_remaining:
            raise ValueError("Нельзя выдать больше кронштейнов, чем есть на складе")

        ordered = supply.quantity
        issue = SupplyIssue(
            supply_id=supply_id,
            quantity=quantity,
            location=location,
            issued_by=user_id,
        )
        self.session.add(issue)
        await self.session.commit()
        await self.session.refresh(issue)

        issued = issued_before + quantity
        return {
            "id": issue.id,
            "supply_id": issue.supply_id,
            "quantity": issue.quantity,
            "location": issue.location,
            "issued_by": issue.issued_by,
            "issued_at": issue.issued_at,
            "ordered": ordered,
            "issued": issued,
            "stock_remaining": ordered - issued,
        }

    async def issue_device(
        self,
        device_id: int,
        user_id: int,
        location: str,
    ) -> DeviceIssue:
        location = location.strip()
        if not location:
            raise ValueError("Укажите локацию выдачи")
        if len(location) > 255:
            raise ValueError("Длина локации не должна превышать 255 символов")

        device = await self.session.scalar(
            select(Devices).where(Devices.id == device_id).with_for_update()
        )
        if device is None:
            raise DeviceNotFound
        if device.device_type == DeviceType.BRACKET.value:
            raise ValueError("Кронштейны выдаются по количеству, а не по устройствам")
        if device.status != "На складе":
            raise ValueError("Устройство уже выдано")

        existing_issue = await self.session.scalar(
            select(DeviceIssue.id).where(DeviceIssue.device_id == device_id)
        )
        if existing_issue is not None:
            raise ValueError("Устройство уже выдано")

        issue = DeviceIssue(
            device_id=device_id,
            location=location,
            issued_by=user_id,
        )
        device.status = "Выдан"
        self.session.add(issue)
        await self.session.commit()
        await self.session.refresh(issue)
        await self.device_cache.invalidate()
        return issue

    async def _get_issued_quantity(self, supply_id: int) -> int:
        result = await self.session.execute(
            select(func.coalesce(func.sum(SupplyIssue.quantity), 0)).where(
                SupplyIssue.supply_id == supply_id
            )
        )
        return result.scalar_one()