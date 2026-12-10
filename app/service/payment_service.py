from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import StorageBalance, StorageBalanceHistory, Supply
from service.cache_service import CacheServiceSupply


class PaymentService:
    def __init__(
        self,
        session: AsyncSession,
        supply_cache: CacheServiceSupply,
    ):
        self.session = session
        self.supply_cache = supply_cache

    async def pay_supply(self, supply_id: int, user_id: int) -> dict:
        supply = await self.session.scalar(
            select(Supply).where(Supply.id == supply_id).with_for_update()
        )
        if supply is None:
            raise ValueError("Поставка не найдена")
        if supply.status_payment == "Оплачен":
            raise ValueError("Поставка уже оплачена")

        balance = await self.session.scalar(
            select(StorageBalance).order_by(StorageBalance.id).with_for_update()
        )
        if balance is None:
            raise ValueError("Баланс склада не настроен")

        cost = Decimal(supply.quantity) * supply.unit_price
        if cost <= 0:
            raise ValueError("Стоимость поставки должна быть больше нуля")

        balance_before = balance.balance
        if balance_before < cost:
            raise ValueError("Недостаточно средств на балансе")

        balance_after = balance_before - cost
        balance.balance = balance_after
        supply.status_payment = "Оплачен"

        history = StorageBalanceHistory(
            supply_id=supply.id,
            user_id=user_id,
            amount=-cost,
            balance_before=balance_before,
            balance_after=balance_after,
            description="Оплата поставки",
        )
        self.session.add(history)

        await self.session.commit()
        await self.session.refresh(history)
        await self.supply_cache.invalidate()

        return {
            "supply_id": supply.id,
            "status_payment": supply.status_payment,
            "amount": -cost,
            "balance_before": balance_before,
            "balance_after": balance_after,
            "history_id": history.id,
        }
