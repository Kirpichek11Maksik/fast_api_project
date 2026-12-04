import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from excepction import UserNotFound, UserNotCorrectPassword
from schema.user import UserLoginSchema
from service.auth_service import AuthService
from service.user_service import UserService


def make_service(user):
    user_service = MagicMock(spec=UserService)
    user_service.get_user_by_username = AsyncMock(return_value=user)
    mail_client = MagicMock()
    return AuthService(user_service, mail_client)


def test_login_user_not_found():
    service = make_service(None)
    with pytest.raises(UserNotFound):
        asyncio.run(service.login("admin", "123"))


def test_login_wrong_password():
    user = MagicMock(id=1, password="right")
    service = make_service(user)
    with pytest.raises(UserNotCorrectPassword):
        asyncio.run(service.login("admin", "wrong"))


def test_login_ok():
    user = MagicMock(id=1, password="right")
    service = make_service(user)
    result = asyncio.run(service.login("admin", "right"))
    assert isinstance(result, UserLoginSchema)
    assert result.user_id == 1