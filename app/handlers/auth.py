from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from depency import get_auth_service
from excepction import UserNotCorrectPassword, UserNotFound
from service.auth_service import AuthService
from schema.user import LoginRequestSchema, UserLoginSchema


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserLoginSchema)
async def login(
    body: LoginRequestSchema,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    try:
        return await auth_service.login(body.identifier, body.password)
    except UserNotFound:
        raise HTTPException(status_code=404, detail="User not found")
    except UserNotCorrectPassword:
        raise HTTPException(status_code=401, detail="Incorrect password")


@router.get("/login/yandex")
async def login_yandex(
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    redirect_url = auth_service.get_yandex_redirect_url()
    return RedirectResponse(redirect_url)


@router.get("/yandex")
async def yandex_auth(code: str, auth_service: Annotated[AuthService, Depends(get_auth_service)]):
    return await auth_service.yandex_auth(code)


