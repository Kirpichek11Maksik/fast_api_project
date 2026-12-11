import logging
from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from depency import get_auth_service
from excepction import UserNotCorrectPassword, UserNotFound, YandexEmailMissing
from service.auth_service import AuthService
from schema.user import LoginRequestSchema, UserLoginSchema


router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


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
    try:
        redirect_url = auth_service.get_yandex_redirect_url()
    except RuntimeError as error:
        return RedirectResponse("/#error=" + quote(str(error)))
    return RedirectResponse(redirect_url)


@router.get("/yandex")
async def yandex_auth(
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    code: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
):
    if error or not code:
        message = error_description or "Вход через Яндекс отменён"
        return RedirectResponse("/#error=" + quote(message))
    try:
        data = await auth_service.yandex_auth(code)
    except YandexEmailMissing:
        return RedirectResponse("/#error=" + quote("В аккаунте Яндекса не указан email"))
    except Exception:
        logger.exception("Yandex auth failed")
        return RedirectResponse("/#error=" + quote("Не удалось войти через Яндекс"))
    return RedirectResponse(f"/#token={data.access_token}")


