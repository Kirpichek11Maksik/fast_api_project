from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from depency import get_auth_service
from excepction import UserNotCorrectPassword, UserNotFound
from service.auth_service import AuthService
from schema.user import UserCreateSchema, UserLoginSchema


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserLoginSchema)
async def login(
    body: UserCreateSchema,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    try:
        return await auth_service.login(body.username, body.password)
    except UserNotFound:
        raise HTTPException(status_code=404, detail="User not found")
    except UserNotCorrectPassword:
        raise HTTPException(status_code=401, detail="Incorrect password")