from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Transcript:
    text: str
    language_code: str | None  # language the engine detected, e.g. "hi-IN"


class SpeechProvider(ABC):
    @abstractmethod
    async def transcribe(self, audio: bytes, filename: str) -> Transcript:
        """Speech -> text, in whatever language was spoken."""

    @abstractmethod
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Text in one language -> text in another."""

    @abstractmethod
    async def synthesize(self, text: str, lang: str) -> bytes:
        """Text -> speech. Returns raw WAV bytes."""

    async def close(self) -> None:
        """Release network connections. Override if needed."""