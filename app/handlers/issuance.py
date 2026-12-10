from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from depency import get_request_user_id, get_issue_supply
from schema.issue_models import DeviceIssueCreateSchema, DeviceIssueSchema, SupplyIssueCreateSchema
from service.issuance_service import IssueService


router = APIRouter(prefix="/issuance", tags=["issuance"])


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
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )