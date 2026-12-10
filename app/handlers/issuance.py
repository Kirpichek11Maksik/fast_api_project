from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from depency import get_request_user_id, get_issue_supply
from schema.issue_models import (
    DeviceIssueCreateSchema,
    DeviceIssueSchema,
    IssueDetailsUpdateSchema,
    IssueLocationHistorySchema,
    IssuedBracketSchema,
    SupplyIssueCreateSchema,
)
from schema.device_models import DeviceSchema
from service.issuance_service import IssueService


router = APIRouter(prefix="/issuance", tags=["issuance"])


@router.get("/issued/devices", response_model=list[DeviceSchema])
async def get_issued_devices(
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    return await issuance_serv.get_issued_devices()


@router.delete("/issued/devices/{device_id}")
async def cancel_device_issue(
    device_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    try:
        cancelled = await issuance_serv.cancel_device_issue(device_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    if not cancelled:
        raise HTTPException(status_code=404, detail="Устройство не найдено")
    return {"msg": "Выдача отменена, устройство возвращено на склад"}


@router.get("/issued/brackets", response_model=list[IssuedBracketSchema])
async def get_issued_brackets(
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    return await issuance_serv.get_issued_brackets()


@router.delete("/issued/brackets/{issue_id}")
async def cancel_bracket_issue(
    issue_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    try:
        result = await issuance_serv.cancel_bracket_issue(issue_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return {"msg": "Выдача отменена, количество возвращено на склад", **result}


@router.post("/{supply_id}/issue")
async def issue_supply_bracket(
    supply_id: int,
    issue: SupplyIssueCreateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        return await issuance_serv.issue_supply(
            supply_id,
            issue.quantity,
            user_id,
            issue.location,
            issue.fullname,
            issue.description,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.post("/devices/{device_id}/issue", response_model=DeviceIssueSchema)
async def issue_device(
    device_id: int,
    issue: DeviceIssueCreateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        return await issuance_serv.issue_device(
            device_id,
            user_id,
            issue.location,
            issue.fullname,
            issue.description,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.patch("/issued/devices/{device_id}", summary="Изменить место выдачи устройства")
async def update_device_issue(
    device_id: int,
    issue: IssueDetailsUpdateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        result = await issuance_serv.update_device_issue_details(
            device_id,
            user_id,
            issue.model_dump(exclude_unset=True),
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result


@router.patch("/issued/brackets/{issue_id}", summary="Изменить место выдачи кронштейнов")
async def update_bracket_issue(
    issue_id: int,
    issue: IssueDetailsUpdateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    try:
        result = await issuance_serv.update_bracket_issue_details(
            issue_id,
            user_id,
            issue.model_dump(exclude_unset=True),
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result


@router.get(
    "/issued/devices/{device_id}/location-history",
    response_model=list[IssueLocationHistorySchema],
)
async def get_device_location_history(
    device_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    result = await issuance_serv.get_device_location_history(device_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result


@router.get(
    "/issued/brackets/{issue_id}/location-history",
    response_model=list[IssueLocationHistorySchema],
)
async def get_bracket_location_history(
    issue_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    result = await issuance_serv.get_bracket_location_history(issue_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result