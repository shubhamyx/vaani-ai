import base64

import httpx

from app import config
from app.providers.base import SpeechProvider, Transcript


class SarvamError(Exception):
    pass


class SarvamProvider(SpeechProvider):
    def __init__(self, api_key: str):
        if not api_key:
            raise SarvamError("SARVAM_API_KEY is missing. Check backend/.env")
        # One shared client = connections get reused = faster calls.
        self._http = httpx.AsyncClient(
            base_url=config.SARVAM_BASE_URL,
            headers={"api-subscription-key": api_key},
            timeout=30.0,
        )

    @staticmethod
    def _check(resp: httpx.Response, step: str) -> dict:
        if resp.status_code != 200:
            raise SarvamError(f"{step} failed ({resp.status_code}): {resp.text}")
        return resp.json()

    async def transcribe(self, audio: bytes, filename: str) -> Transcript:
        resp = await self._http.post(
            "/speech-to-text",
            files={"file": (filename, audio)},
            data={"model": config.STT_MODEL, "mode": "transcribe"},
        )
        body = self._check(resp, "speech-to-text")
        return Transcript(
            text=(body.get("transcript") or "").strip(),
            language_code=body.get("language_code"),
        )

    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        if not text or source_lang == target_lang:
            return text  # nothing to do, and saves an API call
        payload = {
            "input": text,
            "source_language_code": source_lang,
            "target_language_code": target_lang,
            "model": config.TRANSLATE_MODEL,
        }
        if config.TRANSLATE_MODEL.startswith("mayura"):  # only Mayura has modes
            payload["mode"] = config.TRANSLATE_MODE
        resp = await self._http.post("/translate", json=payload)
        return self._check(resp, "translate")["translated_text"]

    async def synthesize(self, text: str, lang: str) -> bytes:
        payload = {"text": text, "language_code": lang, "model": config.TTS_MODEL}
        if config.TTS_SPEAKER:
            payload["speaker"] = config.TTS_SPEAKER
        resp = await self._http.post("/text-to-speech", json=payload)
        audios = self._check(resp, "text-to-speech").get("audios") or []
        if not audios:
            raise SarvamError("text-to-speech returned no audio")
        return base64.b64decode(audios[0])

    async def close(self) -> None:
        await self._http.aclose()