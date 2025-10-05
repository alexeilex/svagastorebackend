import asyncio
import sys
import os
from pathlib import Path
import pytest
import pytest_asyncio
from httpx import AsyncClient
from httpx import ASGITransport

# Ensure project `src` package is importable when running tests from repository root
ROOT = Path(__file__).resolve().parents[1]
# Add project root to sys.path so Python can find the `src` package directory
sys.path.insert(0, str(ROOT))

# Use a dedicated test sqlite file to avoid interfering with development DB
os.environ.setdefault("DATABASE_URL", f"sqlite+aiosqlite:///{ROOT / 'data' / 'test_sqlite.db'}")

from src.main import app

# After importing app, ensure DB tables exist for tests
import asyncio
from src.app.db import session as db_session
from src.app.db import models


async def _create_tables():
    async with db_session.engine.begin() as conn:
        # Drop all tables first to ensure schema matches current models (tests use isolated DB)
        await conn.run_sync(models.Base.metadata.drop_all)
        await conn.run_sync(models.Base.metadata.create_all)


asyncio.get_event_loop().run_until_complete(_create_tables())


@pytest.fixture(scope="module")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture(scope="module")
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
