import asyncio
import uuid
from dataclasses import dataclass, field

from fastapi import WebSocket

MAX_PARTICIPANTS = 2
SEND_TIMEOUT_S = 5


@dataclass
class Participant:
    ws: WebSocket
    role: str   # "driver" or "customer"
    lang: str   # e.g. "kn-IN"
    name: str
    org_id: uuid.UUID             # the company this call belongs to
    api_key_id: uuid.UUID | None  # None for dashboard demo calls
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    def public(self) -> dict:
        """Info that's safe to send to the other person (no socket, no billing ids)."""
        return {"id": self.id, "role": self.role, "lang": self.lang, "name": self.name}

@dataclass
class Room:
    id: str
    participants: dict[str, Participant] = field(default_factory=dict)

    def is_full(self) -> bool:
        return len(self.participants) >= MAX_PARTICIPANTS

    def others(self, me: Participant) -> list[Participant]:
        return [p for p in self.participants.values() if p.id != me.id]

    async def broadcast(self, message: dict) -> None:
        for p in list(self.participants.values()):
            try:
                # Time limit so one half-dead connection can't block everyone else.
                await asyncio.wait_for(p.ws.send_json(message), timeout=SEND_TIMEOUT_S)
            except Exception:
                pass  # socket closed or stuck; its own handler cleans up

    async def send_presence(self) -> None:
        """Tell everyone in the room who is currently here."""
        await self.broadcast({
            "type": "presence",
            "participants": [p.public() for p in self.participants.values()],
        })


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {}

    def get_or_create(self, room_id: str) -> Room:
        if room_id not in self._rooms:
            self._rooms[room_id] = Room(id=room_id)
        return self._rooms[room_id]

    def leave(self, room: Room, participant: Participant) -> None:
        room.participants.pop(participant.id, None)
        if not room.participants:
            self._rooms.pop(room.id, None)  # delete empty rooms