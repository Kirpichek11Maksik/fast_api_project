from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models import UserProfile
from excepction import UserNotNew

class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
    

    async def create_user(self, username: str, password: str, email: str | None = None,) -> UserProfile:
        validate_username = await self.session.scalar(select(UserProfile).where(UserProfile.username == username))
        if validate_username is not None:
            raise UserNotNew
        user = UserProfile(username=username, password=password, email=email)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def yandex_create_user(self, username: str, password: str | None = None, email: str | None = None, yandex_access_token: str | None = None) -> UserProfile:
            validate_username = await self.session.scalar(select(UserProfile).where(UserProfile.username == username))
            if validate_username is not None:
                raise UserNotNew
            user = UserProfile(username=username, password=password, email=email, yandex_access_token=yandex_access_token)
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            return user    

    async def get_user(self, user_id: int) -> UserProfile | None:
        return await self.session.scalar(
            select(UserProfile).where(UserProfile.id == user_id)
        )

    async def get_user_by_username(self, username: str) -> UserProfile | None:
        return await self.session.scalar(
            select(UserProfile).where(UserProfile.username == username)
        )
    async def get_user_by_email(self, email: str) -> UserProfile | None:
        return await self.session.scalar(
            select(UserProfile).where(func.lower(UserProfile.email) == email.strip().lower())
        )

    async def set_login_code(self, user: UserProfile, code: str) -> None:
        user.login_code = code
        await self.session.commit()

    async def clear_login_code(self, user: UserProfile) -> None:
        user.login_code = None
        await self.session.commit()

