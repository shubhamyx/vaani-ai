import logging
import time
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.db import engine, get_session
from app.languages import LANGUAGES, is_supported
from app.logging_setup import request_id_var, setup_logging
from app.pipeline import handle_clip
from app.plans import check_quota
from app.providers import SarvamError, SarvamProvider
from app.ratelimit import Limit, client_ip, limiter
from app.rooms import Participant, RoomManager
from app.routers import auth, billing, keys, usage
from app.ws_auth import AuthError, authenticate
from app.redis_client import redis_client

setup_logging()
log = logging.getLogger("vaani")

MAX_CLIP_BYTES = 2 * 1024 * 1024  # 2 MB, far more than 30 s of speech
API_LIMIT = Limit(300, 60)        # any /api call, per IP
WS_CONNECT_LIMIT = Limit(30, 60)  # new calls per organisation
CLIP_LIMIT = Limit(20, 60)        # voice clips per participant

rooms = RoomManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: one provider (one HTTP connection pool) shared by everyone.
    app.state.provider = SarvamProvider(config.SARVAM_API_KEY)
    if redis_client is not None:
        try:
            await redis_client.ping()
            log.info("redis connected")
        except Exception as e:
            log.warning("redis not reachable at startup", extra={"fields": {"error": repr(e)}})
    log.info("startup")
    yield
    # Shutdown: close outside connections cleanly.
    await app.state.provider.close()
    if redis_client is not None:
        await redis_client.aclose()
    await engine.dispose()
    log.info("shutdown")


app = FastAPI(title="Vaani AI", lifespan=lifespan)

# The React dev server runs on a different port (5173), so allow it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    """Gives each request an id, applies the global API limit, and logs one line per request."""
    rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    ctx = request_id_var.set(rid)
    start = time.perf_counter()
    ip = client_ip(request)
    try:
        retry = 0
        if request.url.path.startswith("/api/"):
            retry = await limiter.hit(f"api:{ip}", API_LIMIT)
        if retry:
            response = JSONResponse(
                {"detail": f"Too many requests. Try again in {retry} s."},
                status_code=429, headers={"Retry-After": str(retry)},
            )
        else:
            response = await call_next(request)
    except Exception:
        log.exception("unhandled error", extra={"fields": {
            "method": request.method, "path": request.url.path, "ip": ip}})
        request_id_var.reset(ctx)
        raise

    log.info("request", extra={"fields": {
        "method": request.method,
        "path": request.url.path,  # path only: the query string can hold secrets
        "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000),
        "ip": ip,
    }})
    response.headers["X-Request-ID"] = rid  # lets a user quote it in a bug report
    request_id_var.reset(ctx)
    return response


app.include_router(auth.router)
app.include_router(keys.router)
app.include_router(usage.router)
app.include_router(billing.router)


@app.get("/api/health")
async def health(session: AsyncSession = Depends(get_session)):
    db_ok = (await session.execute(text("SELECT 1"))).scalar() == 1
    redis_ok = None  # None = not configured
    if redis_client is not None:
        try:
            redis_ok = await redis_client.ping()
        except Exception:
            redis_ok = False
    return {"status": "ok", "db": db_ok, "redis": redis_ok, "stt": config.STT_MODEL,
            "translate": config.TRANSLATE_MODEL, "mode": config.TRANSLATE_MODE,
            "tts": config.TTS_MODEL}    


@app.get("/api/languages")
async def languages():
    return LANGUAGES


@app.websocket("/ws/{room_id}")
async def call_socket(ws: WebSocket, room_id: str, role: str = "customer",
                      lang: str = "en-IN", name: str = "",
                      api_key: str | None = None, token: str | None = None):
    request_id_var.set(f"ws-{uuid.uuid4().hex[:8]}")  # one id for the whole call
    await ws.accept()

    # Servers send the key in the x-api-key header (query strings end up in logs).
    # Browsers can't set WebSocket headers, but they do send cookies, so the
    # dashboard is authenticated by its httpOnly access_token cookie.
    # authenticate() also checks the plan has minutes left.
    api_key = ws.headers.get("x-api-key") or api_key
    token = token or ws.cookies.get("access_token")
    try:
        caller = await authenticate(api_key, token)
    except AuthError as e:
        log.warning("call rejected", extra={"fields": {"reason": str(e), "ip": client_ip(ws)}})
        await ws.send_json({"type": "error", "message": str(e)})
        await ws.close(code=4401)
        return

    if await limiter.hit(f"ws:{caller.org_id}", WS_CONNECT_LIMIT):
        log.warning("call rate limited", extra={"fields": {"org_id": caller.org_id}})
        await ws.send_json({"type": "error", "message": "Too many new calls. Wait a minute."})
        await ws.close(code=4429)  # our own "too many requests" code
        return

    if not is_supported(lang):
        await ws.send_json({"type": "error", "message": f"Unsupported language: {lang}"})
        await ws.close()
        return

    # Namespace rooms per company: org A's "ABCD" is not org B's "ABCD".
    room = rooms.get_or_create(f"{caller.org_id}:{room_id}")
    if room.is_full():
        await ws.send_json({"type": "error", "message": "Room is full (max 2 people)."})
        await ws.close()
        return

    me = Participant(ws=ws, role=role, lang=lang, name=name or role.title(),
                     org_id=caller.org_id, api_key_id=caller.api_key_id)
    room.participants[me.id] = me
    joined_at = time.monotonic()
    log.info("call joined", extra={"fields": {
        "org_id": caller.org_id, "room": room_id, "role": role, "lang": lang,
        "via_key": caller.api_key_id is not None}})
    try:
        # Everything after joining is inside try, so `finally` always removes us,
        # even if the client vanishes before we can say welcome.
        await ws.send_json({"type": "welcome", "you": me.public(), "room": room_id})
        await room.send_presence()

        provider = ws.app.state.provider
        while True:
            audio = await ws.receive_bytes()  # one push-to-talk clip per message

            # Cheapest check first: is this participant sending clips too fast?
            if await limiter.hit(f"clip:{me.id}", CLIP_LIMIT):
                await ws.send_json({"type": "error", "message": "Too many clips. Wait a few seconds."})
                continue

            # Stop at the next turn once the plan's limit is reached.
            quota = await check_quota(me.org_id)
            if not quota.allowed:
                await ws.send_json({"type": "error", "message": quota.reason})
                await ws.close(code=4402)  # 4402: our own "payment required" code
                return

            if len(audio) > MAX_CLIP_BYTES:
                await ws.send_json({"type": "error", "message": "Clip too long. Keep it under 30 s."})
                continue
            await ws.send_json({"type": "processing"})
            try:
                await handle_clip(provider, room, me, audio)
            except SarvamError as e:
                log.warning("sarvam error", extra={"fields": {"error": str(e)}})
                await ws.send_json({"type": "error", "message": str(e)})
            except httpx.HTTPError as e:
                log.warning("network error", extra={"fields": {"error": repr(e)}})
                await ws.send_json({"type": "error", "message": f"Network error: {e!r}"})
    except WebSocketDisconnect:
        pass
    finally:
        rooms.leave(room, me)
        await room.send_presence()
        log.info("call left", extra={"fields": {
            "org_id": me.org_id, "room": room_id, "role": role,
            "seconds": round(time.monotonic() - joined_at, 1)}})