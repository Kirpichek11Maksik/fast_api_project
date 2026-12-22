import datetime as dt
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".local.env")

import jwt
from client.mail import MailClient
from client.yandex import YandexClient
from excepction import EmailAlreadyExistsError, InvalidLoginCode, UserNotCorrectPassword, UserNotFound, YandexEmailMissing
from schema.user import UserLoginSchema
from service.user_service import UserService
from setting import Settings

settings = Settings()
SECRET_KEY = os.getenv("SECRET_KEY")

class AuthService:

    def __init__(self, user_service: UserService, mail_client: MailClient):
        self.user_service = user_service
        self.settings = settings
        self.yandex_client = YandexClient()
        self.mail_client = mail_client

    async def login(self, email: str, password: str) -> UserLoginSchema:
        user = await self.user_service.get_user_by_email(email)
        if not user:
            raise UserNotFound
        if user.password != password:
            raise UserNotCorrectPassword
        return UserLoginSchema(
            user_id=user.id,
            access_token=self.generate_access_token(user.id),
        )

    async def send_login_code(self, email: str) -> None:
        user = await self.user_service.get_user_by_email(email)
        if user is None:
            return

        recipient_email = user.email
        code = f"{secrets.randbelow(1_000_000):06d}"
        await self.user_service.set_login_code(user, code)
        try:
            await self.mail_client.send_email_task(
                subject="Код для входа",
                code=code,
                to=recipient_email,
            )
        except Exception:
            await self.user_service.clear_login_code(user)
            raise

    async def auth_code_login(self, email: str, code: str) -> UserLoginSchema:
        user = await self.user_service.get_user_by_email(email)
        if user is None or user.login_code is None:
            raise InvalidLoginCode

        if not secrets.compare_digest(user.login_code, code):
            raise InvalidLoginCode

        user_id = user.id
        await self.user_service.clear_login_code(user)
        return UserLoginSchema(
            user_id=user_id,
            access_token=self.generate_access_token(user_id),
        )

    async def register(self, username: str, password: str, email: str) -> UserLoginSchema:
        if await self.user_service.get_user_by_email(email) is not None:
            raise EmailAlreadyExistsError

        user = await self.user_service.create_user(username, password, email)
        return UserLoginSchema(
            user_id=user.id,
            access_token=self.generate_access_token(user.id),
            )

    def get_user_by_email(self, email: str):
        return self.user_service.get_user_by_email(email=email)

    async def yandex_auth(self, code: str):
        user_data = self.yandex_client.get_user_info(code)

        if not user_data.default_email:
            raise YandexEmailMissing

        if user := await self.user_service.get_user_by_email(email=user_data.default_email):
            access_token = self.generate_access_token(user_id=user.id)
            return UserLoginSchema(user_id=user.id, access_token=access_token)

        created_user = await self.user_service.yandex_create_user(
            yandex_access_token=user_data.access_token,
            username=user_data.login,
            password=secrets.token_urlsafe(16),
            email=user_data.default_email,
        )
        access_token = self.generate_access_token(user_id=created_user.id)
        await self.mail_client.send_welcome_email(to=user_data.default_email)
        return UserLoginSchema(user_id=created_user.id, access_token=access_token)

    def get_yandex_redirect_url(self) -> str:
        return self.settings.yandex_redirect_url

    @staticmethod
    def generate_access_token(user_id: int) -> str:
        expires = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=7)
        payload = {"user_id": user_id, "exp": expires}
        return jwt.encode(payload, SECRET_KEY, algorithm="HS256")