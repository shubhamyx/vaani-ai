from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth_cookies import ACCESS_COOKIE
from app.db import get_session
from app.models import User
from app.security import decode_access_token

bearer = HTTPBearer(auto_error=False)  # still accepted, handy for curl and tests


async def get_current_user(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Add `user: User = Depends(get_current_user)` to any endpoint to require login."""
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Not logged in")

    # Browser: httpOnly cookie. Scripts and tests: Authorization header.
    token = request.cookies.get(ACCESS_COOKIE) or (creds.credentials if creds else None)
    if not token:
        raise unauthorized
    user_id = decode_access_token(token)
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