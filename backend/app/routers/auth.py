from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.auth_cookies import REFRESH_COOKIE, clear_auth_cookies, set_auth_cookies
from app.db import get_session
from app.deps import get_current_user
from app.models import Organization, User
from app.ratelimit import Limit, client_ip, enforce, limit_by_ip
from app.schemas import LoginRequest, SignupRequest, UserOut
from app.security import burn_time, hash_password, verify_password
from app.sessions import SessionError, end_session, rotate_session, start_session

router = APIRouter(prefix="/api/auth", tags=["auth"])

EMAIL_TAKEN = HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
BAD_LOGIN = HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")


@router.post("/signup", status_code=status.HTTP_201_CREATED,
             dependencies=[limit_by_ip("signup", Limit(5, 3600))])
async def signup(body: SignupRequest, response: Response, session: AsyncSession = Depends(get_session)):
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

    access, refresh = await start_session(session, user.id)
    set_auth_cookies(response, access, refresh)
    return {"ok": True}  # the tokens travel only in cookies, never in the JSON


@router.post("/login", dependencies=[limit_by_ip("login", Limit(20, 60))])
async def login(body: LoginRequest, request: Request, response: Response,
                session: AsyncSession = Depends(get_session)):
    # 5 tries per 15 min for one email from one IP. Keyed by IP + email (not email
    # alone) so a stranger can't lock a real user out by spamming their email.
    await enforce(f"login:{client_ip(request)}:{body.email.lower()}", Limit(5, 900))

    user = await session.scalar(select(User).where(User.email == body.email.lower()))
    if user is None:
        burn_time(body.password)
        raise BAD_LOGIN  # same message either way: don't reveal which part was wrong
    if not verify_password(body.password, user.password_hash):
        raise BAD_LOGIN

    access, refresh = await start_session(session, user.id)
    set_auth_cookies(response, access, refresh)
    return {"ok": True}


@router.post("/refresh", dependencies=[limit_by_ip("refresh", Limit(30, 60))])
async def refresh(request: Request, session: AsyncSession = Depends(get_session)):
    raw = request.cookies.get(REFRESH_COOKIE)
    try:
        if not raw:
            raise SessionError
        access, new_raw = await rotate_session(session, raw)
    except SessionError:
        # Build the response ourselves: cookies set on an injected Response are
        # thrown away when an HTTPException is raised.
        resp = JSONResponse({"detail": "Session expired. Log in again."}, status_code=401)
        clear_auth_cookies(resp)
        return resp

    resp = JSONResponse({"ok": True})
    set_auth_cookies(resp, access, new_raw)
    return resp


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, session: AsyncSession = Depends(get_session)):
    raw = request.cookies.get(REFRESH_COOKIE)
    if raw:
        await end_session(session, raw)
    resp = Response(status_code=status.HTTP_204_NO_CONTENT)
    clear_auth_cookies(resp)
    return resp


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user