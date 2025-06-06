import asyncio
import pytest_asyncio
import os
import sys
import pytest
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

script_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(script_dir, ".."))
sys.path.append(backend_root)

from app.db import db

# Use an async‐SQLite URL
ASYNC_SQLITE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create a single global asyncio event loop for pytest-asyncio."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def async_engine() -> AsyncEngine:
    """
    Create an async in-memory SQLite engine and create all tables once.
    By importing app.models.sql_models above, SQLModel.metadata now knows
    about Repository, Model, Tag, Task, etc.
    """
    engine = create_async_engine(
        ASYNC_SQLITE_URL,
        echo=False,
        future=True
    )

    # Create all tables for every SQLModel subclass
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest_asyncio.fixture
async def async_session(async_engine: AsyncEngine) -> AsyncSession:
    """
    Provide a fresh AsyncSession for each test (bound to the in-memory engine).
    Also override db.session so your DAO code (which uses db.session) points here.
    """
    AsyncSessionLocal = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        future=True,
    )
    async with AsyncSessionLocal() as session:
        db.session = session   # Now DAO calls `await db.session.execute(...)` work
        yield session
        await session.rollback()