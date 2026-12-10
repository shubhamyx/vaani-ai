import asyncio
import base64
import time

from app.audio import wav_seconds
from app.languages import is_supported
from app.providers import SpeechProvider
from app.rooms import Participant, Room
from app.usage import record_usage

SEND_TIMEOUT_S = 5  # never wait longer than this on one listener's connection


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


async def handle_clip(provider: SpeechProvider, room: Room, speaker: Participant, audio: bytes) -> None:
    timings: dict[str, int] = {}

    # 1. Speech -> text
    t = time.perf_counter()
    transcript = await provider.transcribe(audio, "clip.webm")  # browsers record webm
    timings["stt_ms"] = _ms(t)

    if not transcript.text:
        await speaker.ws.send_json({"type": "error", "message": "Didn't catch that. Try again."})
        return

    # Prefer the detected language (handles someone switching to Hindi mid-call),
    # fall back to the language they picked.
    source_lang = transcript.language_code if is_supported(transcript.language_code) else speaker.lang

    translations = []
    for listener in room.others(speaker):
        # 2. Translate into the listener's language
        t = time.perf_counter()
        translated = await provider.translate(transcript.text, source_lang, listener.lang)
        timings["translate_ms"] = _ms(t)

        # 3. Text -> speech in the listener's language
        t = time.perf_counter()
        wav = await provider.synthesize(translated, listener.lang)
        timings["tts_ms"] = _ms(t)
        timings["total_ms"] = sum(v for k, v in timings.items() if k != "total_ms")

        # 4. Send to the listener, with a time limit (see the half-dead socket bug).
        try:
            await asyncio.wait_for(
                listener.ws.send_json({
                    "type": "heard",
                    "from": speaker.public(),
                    "original": transcript.text,
                    "source_lang": source_lang,
                    "translated": translated,
                    "target_lang": listener.lang,
                    "audio_b64": base64.b64encode(wav).decode("ascii"),
                    "timings": timings,
                }),
                timeout=SEND_TIMEOUT_S,
            )
        except Exception:
            continue  # not delivered -> not billed

        # 5. Delivered: record it. Billed to the speaker's org and key.
        await record_usage(
            org_id=speaker.org_id,
            api_key_id=speaker.api_key_id,
            audio_seconds=wav_seconds(wav),
            chars_translated=len(transcript.text),
            chars_spoken=len(translated),
            source_lang=source_lang,
            target_lang=listener.lang,
            latency_ms=timings["total_ms"],
        )
        translations.append({"lang": listener.lang, "text": translated})

    # 6. Confirm to the speaker what was heard and what was sent
    await speaker.ws.send_json({
        "type": "said",
        "original": transcript.text,
        "source_lang": source_lang,
        "translations": translations,
        "timings": timings,
    })