import logging
import uuid

from app.db import SessionLocal
from app.models import UsageEvent

log = logging.getLogger(__name__)


async def record_usage(*, org_id: uuid.UUID, api_key_id: uuid.UUID | None, audio_seconds: float,
                       chars_translated: int, chars_spoken: int, source_lang: str,
                       target_lang: str, latency_ms: int) -> None:
    """
    Saves one usage row in its own short session.
    A failed write is logged, never raised: the person already heard the
    translation, and a database hiccup must not break a live call.
    """
    try:
        async with SessionLocal() as session:
            session.add(UsageEvent(
                org_id=org_id, api_key_id=api_key_id, audio_seconds=audio_seconds,
                chars_translated=chars_translated, chars_spoken=chars_spoken,
                source_lang=source_lang, target_lang=target_lang, latency_ms=latency_ms,
            ))
            await session.commit()
    except Exception:
        log.exception("failed to record usage for org %s", org_id)