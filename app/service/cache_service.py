import json
from schema.device_models import DeviceSchema
from schema.supply_models import Supply as SupplySchema
from redis.asyncio import Redis
from pydantic import TypeAdapter

class CacheServiceSupply:
    KEY = "supplies"
    TTL = 60

    def __init__(self, redis: Redis):
        self.redis = redis
        self._adapter = TypeAdapter(list[SupplySchema])

    async def get_supplies(self) -> list[SupplySchema] | None:
        raw = await self.redis.get(self.KEY)
        if raw is None:
            return None
        return self._adapter.validate_json(raw)

    async def set_supplies(self, supplies: list[SupplySchema]) -> None:
        await self.redis.set(self.KEY, self._adapter.dump_json(supplies), ex=self.TTL)

    async def invalidate(self) -> None:
        await self.redis.delete(self.KEY)

class CacheServiceDevice:
    KEY = "devices:v2"
    TTL = 60

    def __init__(self, redis: Redis):
        self.redis = redis
        self._adapter = TypeAdapter(list[DeviceSchema])

    async def get_devices(self) -> list[DeviceSchema] | None:
        raw = await self.redis.get(self.KEY)
        if raw is None:
            return None
        return self._adapter.validate_json(raw)

    async def set_devices(self, devices: list[DeviceSchema]) -> None:
        await self.redis.set(self.KEY, self._adapter.dump_json(devices), ex=self.TTL)

    async def invalidate(self) -> None:
        await self.redis.delete(self.KEY)