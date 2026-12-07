import os 
from dotenv import load_dotenv
load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_BASE_URL ="https://api.sarvam.ai"

STT_MODEL = os.getenv("STT_MODEL", "saaras:v4")          # speech -> text
TRANSLATE_MODEL = os.getenv("TRANSLATE_MODEL", "mayura:v1")  # text -> text
TTS_MODEL = os.getenv("TTS_MODEL", "bulbul:v3")          # text -> speech
TTS_SPEAKER = os.getenv("TTS_SPEAKER", "").strip() or None  # None = default voice
