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
JWT_SECRET = os.getenv("JWT_SECRET", "")
TRIAL_DAYS = int(os.getenv("TRIAL_DAYS", "7"))  # 7 days
TRIAL_MINUTES = float(os.getenv("TRIAL_MINUTES","30"))
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "")
RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")
RAZORPAY_PLAN_IDS = {
    "starter": os.getenv("RAZORPAY_PLAN_STARTER", ""),
    "growth": os.getenv("RAZORPAY_PLAN_GROWTH", ""),
}
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "15"))
REFRESH_TOKEN_DAYS = int(os.getenv("REFRESH_TOKEN_DAYS", "30"))
# Cookies marked Secure are only sent over HTTPS. Off locally (http), on in production.
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
REDIS_URL = os.getenv("REDIS_URL","") 