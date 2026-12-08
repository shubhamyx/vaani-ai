"""
Database setup: one engine (connection pool) for the whole app,
and a session per request.
"""
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app import config

if not config.DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Check backend/.env")

# pool_pre_ping: test a connection before using it, so a DB restart doesn't break the app.
engine = create_async_engine(config.DATABASE_URL, pool_pre_ping=True)

# A factory that makes sessions. expire_on_commit=False keeps objects usable after commit.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Every table class will inherit from this."""


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: gives an endpoint a session and closes it afterwards."""
    async with SessionLocal() as session:
        yield session