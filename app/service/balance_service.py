from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import StorageBalance, StorageBalanceHistory, UserProfile
from schema.balance_models import BalanceHistorySchema


class BalanceService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_balance(self) -> Decimal | None:
        return await self.session.scalar(
            select(StorageBalance.balance)
            .order_by(StorageBalance.id)
            .limit(1)
        )

    async def get_history(self) -> list[BalanceHistorySchema]:
        rows = (
            await self.session.execute(
                select(StorageBalanceHistory, UserProfile.username)
                .outerjoin(
                    UserProfile,
                    UserProfile.id == StorageBalanceHistory.user_id,
                )
                .order_by(
                    StorageBalanceHistory.created_at.desc(),
                    StorageBalanceHistory.id.desc(),
                )
            )
        ).all()
        return [
            BalanceHistorySchema(
                id=history.id,
                supply_id=history.supply_id,
                amount=history.amount,
                balance_before=history.balance_before,
                balance_after=history.balance_after,
                description=history.description,
                created_at=history.created_at,
                user_id=history.user_id,
                username=username,
            )
            for history, username in rows
        ]
