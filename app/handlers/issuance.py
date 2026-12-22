from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from depency import get_request_user_id, get_issue_supply
from schema.issue_models import (
    DeviceIssueCreateSchema,
    DeviceIssueSchema,
    IssueDetailsUpdateSchema,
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

@router.get("/issued/brackets", response_model=list[IssuedBracketSchema])
async def get_issued_brackets(
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    return await issuance_serv.get_issued_brackets()


@router.post("/{supply_id}/issue")
async def issue_supply_bracket(
    supply_id: int,
    issue: SupplyIssueCreateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    return await issuance_serv.issue_supply(
        supply_id,
        issue.quantity,
        user_id,
        issue.location,
        issue.fullname,
        issue.description,
    )

@router.post("/devices/{device_id}/issue", response_model=DeviceIssueSchema)
async def issue_device(
    device_id: int,
    issue: DeviceIssueCreateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    return await issuance_serv.issue_device(
        device_id,
        user_id,
        issue.location,
        issue.fullname,
        issue.description,
    )


@router.patch("/issued/devices/{device_id}")
async def update_device_issue(
    device_id: int,
    issue: IssueDetailsUpdateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    result = await issuance_serv.update_device_issue_details(
        device_id,
        user_id,
        issue.model_dump(exclude_unset=True),
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result


@router.patch("/issued/brackets/{issue_id}")
async def update_bracket_issue(
    issue_id: int,
    issue: IssueDetailsUpdateSchema,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
    user_id: int = Depends(get_request_user_id),
):
    result = await issuance_serv.update_bracket_issue_details(
        issue_id,
        user_id,
        issue.model_dump(exclude_unset=True),
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return result

@router.delete("/issued/devices/{device_id}")
async def cancel_device_issue(
    device_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    cancelled = await issuance_serv.cancel_device_issue(device_id)
    if not cancelled:
        raise HTTPException(status_code=404, detail="Устройство не найдено")
    return {"msg": "Выдача отменена, устройство возвращено на склад"}

@router.delete("/issued/brackets/{issue_id}")
async def cancel_bracket_issue(
    issue_id: int,
    issuance_serv: Annotated[IssueService, Depends(get_issue_supply)],
):
    result = await issuance_serv.cancel_bracket_issue(issue_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Запись выдачи не найдена")
    return {"msg": "Выдача отменена, количество возвращено на склад", **result}

