from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models import Devices, Supply
from schema.supply_models import Supply as SupplySchema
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

    async def create_supply(self, supply: Supply) -> Supply:
        self.session.add(supply)
        await self.session.commit()
        await self.session.refresh(supply)
        await self.supply_cache.invalidate()
        return supply

    async def delete_supply(self, supply_id: int) -> bool:
        result = await self.session.execute(delete(Supply).where(Supply.id == supply_id))
        if result.rowcount == 0:
            await self.session.rollback()
            raise SupplyNotFound
        await self.session.commit()
        await self.supply_cache.invalidate()
        return True