import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.models import RefreshToken
from app.security import create_access_token, hash_token, new_refresh_token


class SessionError(Exception):
    """The refresh token is missing, unknown, expired, revoked or reused."""


async def start_session(
    db: AsyncSession, user_id: uuid.UUID, family_id: uuid.UUID | None = None
) -> tuple[str, str]:
    """Creates a refresh token row and returns (access_token, raw_refresh_token)."""
    raw, token_hash = new_refresh_token()
    db.add(RefreshToken(
        user_id=user_id,
        family_id=family_id or uuid.uuid4(),  # a fresh login starts a new family
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=config.REFRESH_TOKEN_DAYS),
    ))
    await db.commit()
    return create_access_token(user_id), raw


async def rotate_session(db: AsyncSession, raw: str) -> tuple[str, str]:
    """Swaps a valid refresh token for a new pair. Each refresh token works exactly once."""
    now = datetime.now(timezone.utc)
    row = await db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(raw)))
    if row is None:
        raise SessionError

    if row.revoked_at is not None:
        # This token was already used. Either the user or a thief holds a copy,
        # and we can't tell which, so we end that whole login chain.
        await db.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == row.family_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=now)
        )
        await db.commit()
        raise SessionError

    if row.expires_at <= now:
        raise SessionError

    row.revoked_at = now  # used up; committed together with the new token below
    return await start_session(db, row.user_id, row.family_id)


async def end_session(db: AsyncSession, raw: str) -> None:
    row = await db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(raw)))
    if row and row.revoked_at is None:
        row.revoked_at = datetime.now(timezone.utc)
        await db.commit()