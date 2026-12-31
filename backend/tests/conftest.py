import os
import uuid

import pytest

# ---------------------------------------------------------------------------
# Test settings. These must be set BEFORE the app is imported, because
# app.config reads the environment once, at import time.
# ---------------------------------------------------------------------------
TEST_DB = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://vaani:vaani_dev_pw@localhost:5433/vaani_test",
)
# Every test wipes all tables. Never let that happen to a real database.
if not TEST_DB.rsplit("/", 1)[-1].endswith("_test"):
    raise RuntimeError(f"Refusing to run: {TEST_DB} is not a *_test database.")

os.environ["DATABASE_URL"] = TEST_DB
os.environ["REDIS_URL"] = ""                       # use the in-memory rate limiter
os.environ["RAZORPAY_WEBHOOK_SECRET"] = "test_webhook_secret"
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-not-for-production")
os.environ.setdefault("SARVAM_API_KEY", "test")    # never called in tests

import httpx  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.ratelimit import limiter  # noqa: E402

PASSWORD = "Str0ng-pass-123"


@pytest.fixture(autouse=True)
async def clean_state():
    """Runs around EVERY test: empty all tables and rate-limit counters first."""
    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    if hasattr(limiter, "_counts"):  # the memory limiter
        limiter._counts.clear()
        limiter._expires.clear()
    yield
    # Each test runs in its own event loop; pooled DB connections belong to the
    # old loop, so drop them and let the next test open fresh ones.
    await engine.dispose()


def make_client() -> httpx.AsyncClient:
    """An HTTP client that calls the app in memory: no server, no network.
    It keeps cookies between requests, like a browser."""
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver")


@pytest.fixture
async def client():
    async with make_client() as c:
        yield c


@pytest.fixture
def signup_user(client):
    """Call `await signup_user()` to create an account; the client is then logged in."""

    async def _signup(email: str | None = None) -> str:
        email = email or f"user-{uuid.uuid4().hex[:8]}@acme-logistics.in"
        r = await client.post(
            "/api/auth/signup",
            json={"company_name": "Test Co", "email": email, "password": PASSWORD},
        )
        assert r.status_code == 201, r.text
        return email

    return _signup