from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.db import engine, get_session
from app.languages import LANGUAGES, is_supported
from app.pipeline import handle_clip
from app.plans import check_quota
from app.providers import SarvamError, SarvamProvider
from app.rooms import Participant, RoomManager
from app.routers import auth, billing, keys, usage
from app.ws_auth import AuthError, authenticate

MAX_CLIP_BYTES = 2 * 1024 * 1024  # 2 MB, far more than 30 s of speech

rooms = RoomManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: one provider (one HTTP connection pool) shared by everyone.
    app.state.provider = SarvamProvider(config.SARVAM_API_KEY)
    yield
    # Shutdown: close outside connections cleanly.
    await app.state.provider.close()
    await engine.dispose()


app = FastAPI(title="Vaani AI", lifespan=lifespan)

# The React dev server runs on a different port (5173), so allow it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(keys.router)
app.include_router(usage.router)
app.include_router(billing.router)


@app.get("/api/health")
async def health(session: AsyncSession = Depends(get_session)):
    db_ok = (await session.execute(text("SELECT 1"))).scalar() == 1
    return {"status": "ok", "db": db_ok, "stt": config.STT_MODEL,
            "translate": config.TRANSLATE_MODEL, "mode": config.TRANSLATE_MODE,
            "tts": config.TTS_MODEL}


@app.get("/api/languages")
async def languages():
    return LANGUAGES


@app.websocket("/ws/{room_id}")
async def call_socket(ws: WebSocket, room_id: str, role: str = "customer",
                      lang: str = "en-IN", name: str = "",
                      api_key: str | None = None, token: str | None = None):
    await ws.accept()

       # Servers send the key in the x-api-key header (query strings end up in logs).
    # Browsers can't set WebSocket headers, but they do send cookies, so the
    # dashboard is authenticated by its httpOnly access_token cookie.
    # ?token= still works for scripts and old clients.
    # authenticate() also checks the plan has minutes left.
    api_key = ws.headers.get("x-api-key") or api_key
    token = token or ws.cookies.get("access_token")
    try:
        caller = await authenticate(api_key, token)
    except AuthError as e:
        await ws.send_json({"type": "error", "message": str(e)})
        await ws.close(code=4401)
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
    try:
        # Everything after joining is inside try, so `finally` always removes us,
        # even if the client vanishes before we can say welcome.
        await ws.send_json({"type": "welcome", "you": me.public(), "room": room_id})
        await room.send_presence()

        provider = ws.app.state.provider
        while True:
            audio = await ws.receive_bytes()  # one push-to-talk clip per message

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
                await ws.send_json({"type": "error", "message": str(e)})
            except httpx.HTTPError as e:
                await ws.send_json({"type": "error", "message": f"Network error: {e!r}"})
    except WebSocketDisconnect:
        pass
    finally:
        rooms.leave(room, me)
        await room.send_presence()