from typing import Annotated
from fastapi import Depends, FastAPI, APIRouter, HTTPException, status
from sqlalchemy import delete
from models import Supply
from service.supply_service import SupplyService
from schema.supply_models import CreateSupplySchema
from depency import get_supplies_service, get_cache_service, get_supplies_service, get_request_user_id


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

@router.delete("/delete_supply/{supply_id}")
async def drop_supply(
    supply_id: int,
    supply_serv: Annotated[SupplyService, Depends(get_supplies_service)],
    user_id: int = Depends(get_request_user_id),
):
    await supply_serv.delete_supply(supply_id)
    return {"msg": "Удаление успешно"}