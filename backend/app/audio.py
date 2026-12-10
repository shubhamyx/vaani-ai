import io
import logging
import wave

log = logging.getLogger(__name__)


def wav_seconds(data: bytes) -> float:
    """Length of a WAV file in seconds, read from its header. 0.0 if unreadable."""
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except (wave.Error, EOFError) as e:
        log.warning("could not read WAV duration: %s", e)
        return 0.0