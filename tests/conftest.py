from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.core.redis import redis_client
from app.core.security import create_access_token
from app.db.session import get_db
from app.main import app
from app.models.base import Base, import_models

import_models()


@pytest_asyncio.fixture(autouse=True)
async def setup_redis():
    await redis_client.connect()
    yield
    await redis_client.disconnect()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    # Use TEST_DATABASE_URL if set, otherwise fall back to DATABASE_URL
    # This prevents tests from dropping tables in the development database
    test_db_url = settings.TEST_DATABASE_URL or settings.DATABASE_URL
    if test_db_url == settings.DATABASE_URL:
        pytest.skip(
            "Skipping test: TEST_DATABASE_URL not configured. Set TEST_DATABASE_URL to run tests safely."
        )

    engine = create_async_engine(test_db_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    access_token = create_access_token(subject="admin@mattilda.com")
    return {"Authorization": f"Bearer {access_token}"}
