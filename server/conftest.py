# server/tests/conftest.py
import sys, pathlib, asyncio
import pytest
from fastapi.testclient import TestClient

# Make "app" importable
sys.path.insert(0, str(pathlib.Path(__file__).parent.resolve()))

from app.main import app
from app.config import settings

# ---------------- Your existing fixtures (kept) ----------------

@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(app)

# Always have a valid signing secret for tokens in tests
@pytest.fixture(autouse=True)
def _ensure_secret(monkeypatch):
    if not getattr(settings, "stripe_secret_key", None):
        monkeypatch.setattr(settings, "stripe_secret_key", "testsecret", raising=False)
    yield

# Provide a tiny file path for download tests by default
@pytest.fixture(autouse=True)
def _tmp_file_for_download(tmp_path, monkeypatch):
    f = tmp_path / "song.mp3"
    f.write_bytes(b"ID3\x03\x00\x00")  # tiny header-ish bytes
    monkeypatch.setattr(settings, "file_path", str(f), raising=False)
    yield

# --------------- New: async test DB for /api/subscribe ----------------

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.db import Base, get_session as prod_get_session

@pytest.fixture(scope="session")
def event_loop():
    """Dedicated event loop for session-scoped async setup/teardown."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

# SYNC fixture that returns a real AsyncEngine (not an async generator)
@pytest.fixture(scope="session")
def test_engine(event_loop):
    """In-memory SQLite engine for tests (aiosqlite driver)."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)

    async def _init():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    event_loop.run_until_complete(_init())
    yield engine
    event_loop.run_until_complete(engine.dispose())

# SYNC fixture returning an async sessionmaker (not a coroutine)
@pytest.fixture(scope="session")
def TestSession(test_engine):
    return async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

# Override production DB dependency with our in-memory session for all tests
@pytest.fixture(autouse=True)
def override_db(TestSession):
    async def _get_session():
        async with TestSession() as s:
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    app.dependency_overrides[prod_get_session] = _get_session
    yield
    app.dependency_overrides.pop(prod_get_session, None)