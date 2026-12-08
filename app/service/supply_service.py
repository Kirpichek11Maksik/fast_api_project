from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models import Devices, Supply, SupplyIssue
from schema.supply_models import DeviceType, Supply as SupplySchema
from excepction import SupplyNotFound
from service.cache_service import CacheServiceSupply



class SupplyService:
    def __init__(self, session: AsyncSession, supply_cache: CacheServiceSupply):
        self.session = session
        self.supply_cache = supply_cache

    async def get_supplies(self) -> list[SupplySchema]:
        cached = await self.supply_cache.get_supplies()
        if cached is not None:
            return cached
        supplies = (await self.session.scalars(select(Supply))).all()
        result = [SupplySchema.model_validate(s) for s in supplies]
        await self.supply_cache.set_supplies(result)
        return result

    async def get_supply(self, supply_id: int):
        supply = await self.session.get(Supply, supply_id)
        if supply is None:
            return None
        if supply.device_type == DeviceType.BRACKET.value:
            issued = await self._get_issued_quantity(supply_id)
            issues = (
                await self.session.scalars(
                    select(SupplyIssue)
                    .where(SupplyIssue.supply_id == supply_id)
                    .order_by(SupplyIssue.id)
                )
            ).all()
            return {
                "supply": SupplySchema.model_validate(supply),
                "total_price": supply.quantity * supply.unit_price,
                "ordered": supply.quantity,
                "issued": issued,
                "stock_remaining": supply.quantity - issued,
                "issues": [
                    {
                        "id": issue.id,
                        "quantity": issue.quantity,
                        "location": issue.location,
                        "issued_by": issue.issued_by,
                        "issued_at": issue.issued_at,
                    }
                    for issue in issues
                ],
            }
        registered = await self.session.scalar(
            select(func.count()).select_from(Devices).where(Devices.supply_id == supply_id)
        )
        return {
            "supply": SupplySchema.model_validate(supply),
            "total_price": supply.quantity * supply.unit_price,
            "ordered": supply.quantity,
            "registered": registered,
            "remaining": supply.quantity - registered,
        }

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

    async def _get_issued_quantity(self, supply_id: int) -> int:
        return await self.session.scalar(
            select(func.coalesce(func.sum(SupplyIssue.quantity), 0)).where(
                SupplyIssue.supply_id == supply_id
            )
        )

    async def create_supply(self, supply: Supply) -> Supply:
        self.session.add(supply)
        await self.session.commit()
        await self.session.refresh(supply)
        await self.supply_cache.invalidate()
        return supply

    async def delete_supply(self, supply_id: int) -> bool:
        supply = await self.session.scalar(
            select(Supply).where(Supply.id == supply_id).with_for_update()
        )
        if supply is None:
            await self.session.rollback()
            raise SupplyNotFound

        issue_id = await self.session.scalar(
            select(SupplyIssue.id).where(SupplyIssue.supply_id == supply_id).limit(1)
        )
        if issue_id is not None:
            await self.session.rollback()
            raise ValueError("Нельзя удалить поставку с записями о выдаче")

        result = await self.session.execute(delete(Supply).where(Supply.id == supply_id))
        if result.rowcount == 0:
            await self.session.rollback()
            raise SupplyNotFound
        await self.session.commit()
        await self.supply_cache.invalidate()
        return True