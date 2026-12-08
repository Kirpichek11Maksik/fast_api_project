from typing import Annotated
from fastapi import Depends, APIRouter, HTTPException, status
from models import Supply
from service.supply_service import SupplyService
from schema.supply_models import CreateSupplySchema, SupplyIssueCreateSchema
from depency import get_supplies_service, get_request_user_id

router = APIRouter(prefix="/supply", tags=["supply"])

@router.get("/supplies")
async def get_supplies(supply_serv: Annotated[SupplyService, Depends(get_supplies_service)]):
    return await supply_serv.get_supplies()

@router.get("/{supply_id}")
async def get_supply(supply_id: int, supply_repo: Annotated[SupplyService, Depends(get_supplies_service)]):
    supply = await supply_repo.get_supply(supply_id)
    if supply is None:
        raise HTTPException(status_code=404, detail="Поставка не найдена")
    return supply

@router.post("/create_supply", response_model=CreateSupplySchema)
async def create_supply(
    supply: CreateSupplySchema,
    supply_serv: Annotated[SupplyService, Depends(get_supplies_service)],
    user_id: int = Depends(get_request_user_id),
):
    zxc = Supply(**supply.model_dump())
    return await supply_serv.create_supply(zxc)

@router.post("/{supply_id}/issue")
async def issue_supply(
    supply_id: int,
    issue: SupplyIssueCreateSchema,
    supply_serv: Annotated[SupplyService, Depends(get_supplies_service)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        return await supply_serv.issue_supply(
            supply_id,
            issue.quantity,
            user_id,
            issue.location,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

@router.delete("/delete_supply/{supply_id}")
async def drop_supply(
    supply_id: int,
    supply_serv: Annotated[SupplyService, Depends(get_supplies_service)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        await supply_serv.delete_supply(supply_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    return {"msg": "Удаление успешно"}