import os 
import sys 


import httpx

from app import config  

if len(sys.argv) < 2:
    print("Usage: python test_stt.py <audio_file_path>")
    sys.exit(1)

path = sys.argv[1]
if not config.SARVAM_API_KEY:
    sys.exit("SARVAM_API_KEY is empty. Check backend/.env")

with open(path, "rb") as f:
    resp = httpx.post(
        f"{config.SARVAM_BASE_URL}/speech-to-text",
        headers={"api-subscription-key": config.SARVAM_API_KEY},
        files={"file": (os.path.basename(path), f)},          # multipart upload
        data={"model": config.STT_MODEL, "mode": "transcribe"},
        timeout=30,
    )

print("Status:", resp.status_code)
print(resp.json())