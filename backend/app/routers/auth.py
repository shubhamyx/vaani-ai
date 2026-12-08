from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.db import get_session
from app.deps import get_current_user
from app.models import Organization, User
from app.schemas import LoginRequest, SignupRequest, TokenResponse, UserOut
from app.security import burn_time, create_access_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

EMAIL_TAKEN = HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
BAD_LOGIN = HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(body: SignupRequest, session: AsyncSession = Depends(get_session)):
    email = body.email.lower()
    if await session.scalar(select(User.id).where(User.email == email)):
        raise EMAIL_TAKEN

    org = Organization(
        name=body.company_name.strip(),
        plan="trial",
        trial_ends_at=datetime.now(timezone.utc) + timedelta(days=config.TRIAL_DAYS),
    )
    user = User(org=org, email=email, password_hash=hash_password(body.password), role="owner")
    session.add_all([org, user])
    try:
        await session.commit()
    except IntegrityError:
        # Two signups with the same email at the same moment: the DB's
        # unique constraint catches the one our check above missed.
        await session.rollback()
        raise EMAIL_TAKEN

    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.email == body.email.lower()))
    if user is None:
        burn_time(body.password)
        raise BAD_LOGIN  # same message either way: don't reveal which part was wrong
    if not verify_password(body.password, user.password_hash):
        raise BAD_LOGIN
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user