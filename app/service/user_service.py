from fastapi import Request, Security, security
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models import UserProfile
from excepction import UserNotNew


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_user(self, username: str, password: str) -> UserProfile:
        validate_username = await self.session.scalar(select(UserProfile).where(UserProfile.username == username))
        if validate_username is not None:
            raise UserNotNew
        
        
        user = UserProfile(username=username, password=password)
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

