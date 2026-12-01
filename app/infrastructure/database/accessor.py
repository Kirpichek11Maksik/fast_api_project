from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from setting import Settings

settings = Settings()

engine = create_async_engine(settings.db_url)
SessionLocal = async_sessionmaker(engine, autoflush=False, expire_on_commit=False)

async def get_db_session():
    async with SessionLocal() as session:
        yield session