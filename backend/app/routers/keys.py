import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_current_user
from app.models import ApiKey, User
from app.ratelimit import Limit, enforce
from app.schemas import ApiKeyCreate, ApiKeyCreated, ApiKeyOut
from app.security import generate_api_key

router = APIRouter(prefix="/api/keys", tags=["api keys"])
MAX_ACTIVE_KEYS = 10


@router.post("", response_model=ApiKeyCreated, status_code=status.HTTP_201_CREATED)
async def create_key(body: ApiKeyCreate, user: User = Depends(get_current_user),
                     session: AsyncSession = Depends(get_session)):
    await enforce(f"keys:{user.id}", Limit(10, 3600))  # at most 10 new keys per hour

    active = await session.scalars(
        select(ApiKey.id).where(ApiKey.org_id == user.org_id, ApiKey.revoked_at.is_(None))
    )
    if len(active.all()) >= MAX_ACTIVE_KEYS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Max {MAX_ACTIVE_KEYS} active keys. Revoke one first.")

    full_key, prefix, key_hash = generate_api_key()
    key = ApiKey(org_id=user.org_id, name=body.name.strip(), prefix=prefix, key_hash=key_hash)
    session.add(key)
    await session.commit()
    await session.refresh(key)  # load created_at, which the DB filled in

    return ApiKeyCreated(**ApiKeyOut.model_validate(key).model_dump(), key=full_key)


@router.get("", response_model=list[ApiKeyOut])
async def list_keys(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    result = await session.scalars(
        select(ApiKey).where(ApiKey.org_id == user.org_id).order_by(ApiKey.created_at.desc())
    )
    return result.all()


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_key(key_id: uuid.UUID, user: User = Depends(get_current_user),
                     session: AsyncSession = Depends(get_session)):
    # Filter by org too, so nobody can revoke another company's key by guessing an id.
    key = await session.scalar(select(ApiKey).where(ApiKey.id == key_id, ApiKey.org_id == user.org_id))
    if key is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Key not found")
    if key.revoked_at is None:
        key.revoked_at = datetime.now(timezone.utc)
        await session.commit()
        