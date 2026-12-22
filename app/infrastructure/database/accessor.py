from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from setting import Settings

settings = Settings()

engine = create_async_engine(settings.db_url)
SessionLocal = async_sessionmaker(engine)

async def get_db():
    async with SessionLocal() as session:
        yield session