from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from depency import get_balance_service, get_request_user_id
from schema.balance_models import BalanceHistorySchema, BalanceSchema
from service.balance_service import BalanceService


router = APIRouter(prefix="/balance", tags=["balance"])


@router.get("", response_model=BalanceSchema)
async def get_balance(
    balance_service: Annotated[BalanceService, Depends(get_balance_service)],
    user_id: int = Depends(get_request_user_id),
):
    balance = await balance_service.get_balance()
    if balance is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Баланс не инициализирован в базе данных",
        )
    return {"balance": balance}


@router.get("/history", response_model=list[BalanceHistorySchema])
async def get_balance_history(
    balance_service: Annotated[BalanceService, Depends(get_balance_service)],
    user_id: int = Depends(get_request_user_id),
):
    return await balance_service.get_history()
