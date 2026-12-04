import asyncio
from unittest.mock import MagicMock

from depency import get_auth_service
from service.auth_service import AuthService
from service.user_service import UserService


def test_get_auth_service_dependency():
    user_service = MagicMock(spec=UserService)

    auth_service = asyncio.run(get_auth_service(user_service=user_service, mail_client=MagicMock()))

    assert isinstance(auth_service, AuthService)