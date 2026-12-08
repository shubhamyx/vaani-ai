"""Languages the MVP supports. Keys are the codes Sarvam expects."""

LANGUAGES: dict[str, str] = {
    "en-IN": "English",
    "hi-IN": "हिन्दी",
    "kn-IN": "ಕನ್ನಡ",
    "ta-IN": "தமிழ்",
    "te-IN": "తెలుగు",
}


def is_supported(code: str | None) -> bool:
    return code in LANGUAGES