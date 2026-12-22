import logging
from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from schema.auth import CodeAuthLogin, EmailCodeRequest
from depency import get_auth_service
from excepction import InvalidLoginCode, UserNotCorrectPassword, UserNotFound, YandexEmailMissing
from service.auth_service import AuthService
from schema.user import LoginRequestSchema, UserLoginSchema


router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


@router.post("/auth_email_password", response_model=UserLoginSchema)
async def login(
    body: LoginRequestSchema,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    try:
        return await auth_service.login(body.email, body.password)
    except UserNotFound:
        raise HTTPException(status_code=404, detail="User not found")
    except UserNotCorrectPassword:
        raise HTTPException(status_code=401, detail="Incorrect password")

@router.post("/auth_code/send", status_code=202)
async def send_login_code(
    body: EmailCodeRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    await auth_service.send_login_code(body.email)
    return {"detail": "Если аккаунт существует, код отправлен на почту"}


@router.post("/auth_code", response_model=UserLoginSchema)
async def login_code(
    body: CodeAuthLogin,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
):
    try:
        return await auth_service.auth_code_login(body.email, body.code)
    except InvalidLoginCode:
        raise HTTPException(status_code=401, detail="Неверный или просроченный код")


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


