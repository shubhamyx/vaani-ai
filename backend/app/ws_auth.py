import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db import SessionLocal
from app.models import ApiKey, User
from app.plans import get_quota
from app.security import decode_access_token, hash_api_key


@dataclass
class Caller:
    org_id: uuid.UUID
    api_key_id: uuid.UUID | None  # None when it's the dashboard demo


class AuthError(Exception):
    pass


async def authenticate(api_key: str | None, token: str | None) -> Caller:
    async with SessionLocal() as session:
        if api_key:
            key = await session.scalar(
                select(ApiKey).options(selectinload(ApiKey.org))
                .where(ApiKey.key_hash == hash_api_key(api_key))
            )
            if key is None or key.revoked_at is not None:
                raise AuthError("Invalid or revoked API key")
            org = key.org
            key.last_used_at = datetime.now(timezone.utc)
            await session.commit()
            caller = Caller(org_id=org.id, api_key_id=key.id)

        elif token:
            user_id = decode_access_token(token)
            user = None
            if user_id:
                user = await session.scalar(
                    select(User).options(selectinload(User.org)).where(User.id == user_id)
                )
            if user is None:
                raise AuthError("Session expired. Log in again.")
            org = user.org
            caller = Caller(org_id=org.id, api_key_id=None)

        else:
            raise AuthError("Missing API key")

        quota = await get_quota(session, org)
        if not quota.allowed:
            raise AuthError(quota.reason)
        return caller