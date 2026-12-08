from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.routers import auth
from app.db import engine, get_session
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.languages import LANGUAGES, is_supported
from app.pipeline import handle_clip
from app.providers import SarvamError, SarvamProvider
from app.rooms import Participant, RoomManager

MAX_CLIP_BYTES = 2 * 1024 * 1024  # 2 MB, far more than 30 s of speech

rooms = RoomManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: one provider (one HTTP connection pool) for everyone.
    app.state.provider = SarvamProvider(config.SARVAM_API_KEY)
    yield
    # Runs once at shutdown.
    await app.state.provider.close()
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
                      lang: str = "en-IN", name: str = ""):
    await ws.accept()

    if not is_supported(lang):
        await ws.send_json({"type": "error", "message": f"Unsupported language: {lang}"})
        await ws.close()
        return

    room = rooms.get_or_create(room_id)
    if room.is_full():
        await ws.send_json({"type": "error", "message": "Room is full (max 2 people)."})
        await ws.close()
        return

    me = Participant(ws=ws, role=role, lang=lang, name=name or role.title())
    room.participants[me.id] = me
    await ws.send_json({"type": "welcome", "you": me.public(), "room": room_id})
    await room.send_presence()

    provider = ws.app.state.provider
    try:
        while True:
            audio = await ws.receive_bytes()  # one push-to-talk clip per message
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