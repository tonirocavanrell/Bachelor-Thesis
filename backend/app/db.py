import logging
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import Settings, get_settings

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()


class AsyncDatabaseSession:
    def __init__(self):
        self.session = None
        self.engine = None

    def init(self):
        print(f"Initializing database session... Using {settings.db_url}")
        self.engine = create_async_engine(
            settings.db_url,
            echo=True,
            future=True
        )
        self.session = sessionmaker(
            self.engine,
            expire_on_commit=False,
            class_=AsyncSession
        )()

    async def create_all(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)


db = AsyncDatabaseSession()


async def commit_rollback():
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise