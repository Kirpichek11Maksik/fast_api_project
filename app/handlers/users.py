from typing import Annotated
from fastapi import APIRouter, Depends
from schema.user import UserCreateSchema, UserLoginSchema
from service.auth_service import AuthService
from depency import get_auth_service, get_request_user_id


router = APIRouter(prefix="/user", tags=["user"])


@router.post("/create_user", response_model=UserLoginSchema)
async def create_user(
    body: UserCreateSchema,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    user_id: int = Depends(get_request_user_id)
):
    return await auth_service.register(body.username, body.password, body.email)