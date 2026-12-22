from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from models import DeviceIssue, Devices, StorageBalanceHistory, Supply, SupplyIssue, UserProfile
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
            issue_result = await self.session.execute(
                select(func.coalesce(func.sum(SupplyIssue.quantity), 0)).where(
                    SupplyIssue.supply_id == supply_id
                )
            )
            issued = issue_result.scalar_one()
            issues = (
                await self.session.execute(
                    select(SupplyIssue, UserProfile.username)
                    .outerjoin(UserProfile, UserProfile.id == SupplyIssue.issued_by_user_id)
                    .where(SupplyIssue.supply_id == supply_id)
                    .order_by(SupplyIssue.issued_at.desc(), SupplyIssue.id.desc())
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
                        "fullname": issue.fullname,
                        "description": issue.description,
                        "issued_by_user_id": issue.issued_by_user_id,
                        "issued_by_username": username,
                        "issued_at": issue.issued_at,
                    }
                    for issue, username in issues
                ],
            }
        registered_result = await self.session.execute(
            select(func.count()).select_from(Devices).where(Devices.supply_id == supply_id)
        )
        registered = registered_result.scalar_one()
        issued_result = await self.session.execute(
            select(func.count())
            .select_from(DeviceIssue)
            .join(Devices, DeviceIssue.device_id == Devices.id)
            .where(Devices.supply_id == supply_id)
        )
        issued = issued_result.scalar_one()
        in_stock = registered - issued
        return {
            "supply": SupplySchema.model_validate(supply),
            "total_price": supply.quantity * supply.unit_price,
            "ordered": supply.quantity,
            "registered": registered,
            "issued": issued,
            "in_stock": in_stock,
            "remaining": in_stock,
            "unregistered": supply.quantity - registered,
        }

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

        device_id = await self.session.scalar(
            select(Devices.id).where(Devices.supply_id == supply_id).limit(1)
        )
        if device_id is not None:
            await self.session.rollback()
            raise ValueError("Нельзя удалить поставку с зарегистрированными устройствами")

        await self.session.execute(
            update(StorageBalanceHistory)
            .where(StorageBalanceHistory.supply_id == supply_id)
            .values(supply_id=None)
        )
        result = await self.session.execute(delete(Supply).where(Supply.id == supply_id))
        if result.rowcount == 0:
            await self.session.rollback()
            raise SupplyNotFound
        await self.session.commit()
        await self.supply_cache.invalidate()
        return True