import asyncio
import sys
import time

from app import config
from app.providers import SarvamProvider


async def main(path: str, target_lang: str) -> None:
    provider = SarvamProvider(config.SARVAM_API_KEY)
    try:
        with open(path, "rb") as f:
            audio = f.read()

        t0 = time.perf_counter()
        transcript = await provider.transcribe(audio, path)
        t1 = time.perf_counter()
        print(f"Heard   [{transcript.language_code}] {transcript.text}   ({int((t1-t0)*1000)} ms)")

        translated = await provider.translate(transcript.text, transcript.language_code, target_lang)
        t2 = time.perf_counter()
        print(f"Translated [{target_lang}] {translated}   ({int((t2-t1)*1000)} ms)")

        wav = await provider.synthesize(translated, target_lang)
        t3 = time.perf_counter()
        with open("out.wav", "wb") as f:
            f.write(wav)
        print(f"Speech saved to out.wav   ({int((t3-t2)*1000)} ms)")
        print(f"TOTAL: {int((t3-t0)*1000)} ms")
    finally:
        await provider.close()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python test_pipeline.py <audio file> <target_lang>")
    asyncio.run(main(sys.argv[1], sys.argv[2]))