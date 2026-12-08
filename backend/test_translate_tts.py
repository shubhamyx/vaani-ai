import base64
import sys
import time

import httpx

from app import config

if len(sys.argv) < 4:
    sys.exit('Usage: python test_translate_tts.py "<text>" <source_lang> <target_lang>')

text, source_lang, target_lang = sys.argv[1], sys.argv[2], sys.argv[3]
headers = {"api-subscription-key": config.SARVAM_API_KEY}

# --- 1. Translate ---------------------------------------------------------
t = time.perf_counter()
resp = httpx.post(
    f"{config.SARVAM_BASE_URL}/translate",
    headers=headers,
    json={
        "input": text,
        "source_language_code": source_lang,
        "target_language_code": target_lang,
        "model": config.TRANSLATE_MODEL,
        "mode": "modern-colloquial",  # everyday speech, not textbook language
    },
    timeout=30,
)
print("Translate status:", resp.status_code, f"({int((time.perf_counter()-t)*1000)} ms)")
if resp.status_code != 200:
    sys.exit(resp.text)
translated = resp.json()["translated_text"]
print("Translated:", translated)

# --- 2. Text -> speech ----------------------------------------------------
t = time.perf_counter()
payload = {"text": translated, "language_code": target_lang, "model": config.TTS_MODEL}
if config.TTS_SPEAKER:
    payload["speaker"] = config.TTS_SPEAKER
resp = httpx.post(f"{config.SARVAM_BASE_URL}/text-to-speech", headers=headers, json=payload, timeout=30)
print("TTS status:", resp.status_code, f"({int((time.perf_counter()-t)*1000)} ms)")
if resp.status_code != 200:
    sys.exit(resp.text)

# Sarvam returns the audio as base64 text inside JSON; decode it to real bytes.
audio_b64 = resp.json()["audios"][0]
with open("out.wav", "wb") as f:
    f.write(base64.b64decode(audio_b64))
print("Saved out.wav")