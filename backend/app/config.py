import os 
from dotenv import load_dotenv
load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_BASE_URL ="https://api.sarvam.ai"

STT_MODEL = os.getenv("STT_MODEL", "saaras:v4")          # speech -> text
TRANSLATE_MODEL = os.getenv("TRANSLATE_MODEL", "mayura:v1")  # text -> text
TRANSLATE_MODE = os.getenv("TRANSLATE_MODE", "modern-colloquial")
TTS_MODEL = os.getenv("TTS_MODEL", "bulbul:v3")
TTS_SPEAKER = os.getenv("TTS_SPEAKER", "").strip() or None
DATABASE_URL = os.getenv("DATABASE_URL", "")