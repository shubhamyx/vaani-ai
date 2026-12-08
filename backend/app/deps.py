from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_session
from app.models import User
from app.security import decode_access_token

bearer = HTTPBearer(auto_error=False)  # reads "Authorization: Bearer <token>"


async def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Add `user: User = Depends(get_current_user)` to any endpoint to require login."""
    unauthorized = HTTPException(
        status.HTTP_401_UNAUTHORIZED, "Not logged in", headers={"WWW-Authenticate": "Bearer"}
    )
    if creds is None:
        raise unauthorized
    user_id = decode_access_token(creds.credentials)
    if user_id is None:
        raise unauthorized

    # selectinload: fetch the org in the same go. Async SQLAlchemy can't
    # lazy-load relationships later, so we load what we need up front.
    user = await session.scalar(
        select(User).options(selectinload(User.org)).where(User.id == user_id)
    )
    if user is None:
        raise unauthorized
    return user