import asyncio
import json
from pathlib import Path

from app import config
from app.providers import SarvamProvider

OUT = Path(__file__).resolve().parents[2] / "frontend" / "public" / "demo"

# The script of the demo call. Only the source lines are written by us;
# every translation is produced by the pipeline.
TURNS = [
    {"id": "t1", "who": "Customer", "text": "भैया, मैं गेट के पास खड़ा हूँ।", "src": "hi-IN", "dst": "kn-IN"},
    {"id": "t2", "who": "Rider", "text": "ಬೇಗ ಬನ್ನಿ.", "src": "kn-IN", "dst": "hi-IN"},
    {"id": "t3", "who": "Customer", "text": "दो मिनट, लिफ्ट में हूँ।", "src": "hi-IN", "dst": "kn-IN"},
]


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    provider = SarvamProvider(config.SARVAM_API_KEY)
    manifest = []
    try:
        for t in TURNS:
            original_wav = await provider.synthesize(t["text"], t["src"])
            translated = await provider.translate(t["text"], t["src"], t["dst"])
            translated_wav = await provider.synthesize(translated, t["dst"])

            (OUT / f"{t['id']}-original.wav").write_bytes(original_wav)
            (OUT / f"{t['id']}-translated.wav").write_bytes(translated_wav)

            manifest.append({
                "id": t["id"],
                "who": t["who"],
                "fromLang": t["src"],
                "toLang": t["dst"],
                "original": t["text"],
                "translated": translated,
                "originalAudio": f"/demo/{t['id']}-original.wav",
                "translatedAudio": f"/demo/{t['id']}-translated.wav",
            })
            print(f"{t['id']}: {t['text']}  ->  {translated}")

        # ensure_ascii=False keeps Hindi/Kannada readable in the file
        (OUT / "demo.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote {len(manifest)} turns to {OUT}")
    finally:
        await provider.close()


if __name__ == "__main__":
    asyncio.run(main())