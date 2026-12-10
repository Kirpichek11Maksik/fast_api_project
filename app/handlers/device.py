from typing import Annotated

from fastapi import Depends, APIRouter, HTTPException
from models import Devices
from schema.device_models import DeviceSchema, DeviceCreateSchema
from depency import get_device_service, get_request_user_id
from service.device_service import DeviceService


router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/get_devices/", response_model=list[DeviceSchema])
async def get_devices(device_repo: Annotated[DeviceService, Depends(get_device_service)],):
    devices = await device_repo.get_devices()
    if devices is None:
        raise HTTPException(status_code=404, detail="Девайсы отсутствуют")
    return devices


@router.get("/brackets/stock")
async def get_bracket_stock(
    device_repo: Annotated[DeviceService, Depends(get_device_service)],
):
    return await device_repo.get_bracket_stock()


@router.get("/get_device/{model}", response_model=DeviceSchema)
async def get_device(model: str, device_repo: Annotated[DeviceService, Depends(get_device_service)]):
    device = await device_repo.get_device(model)
    if device is None:
        raise HTTPException(status_code=404, detail="Девайс не найден")
    return device


@router.post("/add_device", response_model=DeviceSchema, include_in_schema=False)
@router.post("/register_device", response_model=DeviceSchema)
async def register_device(
    device: DeviceCreateSchema,
    device_repo: Annotated[DeviceService, Depends(get_device_service)],
    user_id: int = Depends(get_request_user_id),
):
    zxc = Devices(**device.model_dump(), user_id=user_id)
    try:
        return await device_repo.create_device(zxc)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/delete_device/{model}")
async def drop_device(model: str, device_repo: Annotated[DeviceService, Depends(get_device_service)],
                      user_id: int = Depends(get_request_user_id)
                      ):
    try:
        if not await device_repo.delete_device(model):
            raise HTTPException(status_code=404, detail="Устройство с таким серийным номером не найдено")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    return {"msg": "Удаление успешно"}