from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class BalanceSchema(BaseModel):
    balance: Decimal


class BalanceHistorySchema(BaseModel):
    id: int
    supply_id: int | None
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    description: str | None
    created_at: datetime
    user_id: int
    username: str | None
